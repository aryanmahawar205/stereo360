package com.audio360;

import org.pcap4j.util.MacAddress;
import org.pcap4j.core.*;
import org.pcap4j.packet.*;
import org.pcap4j.packet.namednumber.*;

import java.net.*;
import java.util.*;
import java.util.concurrent.*;

public class ArpScanner {

    private static final int SNAPLEN = 65536;
    private static final int READ_TIMEOUT = 10; // ms
    private static final int CAPTURE_TIMEOUT_MS = 3000; // capture time to wait for replies
    private static final int SEND_INTERVAL_MS = 2;

    public String ScanArp(String[] args) throws Exception {
        // 1) choose network interface (non-loopback)
        List<PcapNetworkInterface> nifs = Pcaps.findAllDevs();
        if (nifs == null || nifs.isEmpty()) {
            System.err.println("No network interfaces found.");
            return "No network interfaces found.";
        }
        PcapNetworkInterface nif = null;
        for (PcapNetworkInterface p : nifs) {
            if (p.getAddresses().stream().anyMatch(a -> a.getAddress() instanceof Inet4Address)
                    && !p.isLoopBack()) {
                nif = p;
                break;
            }
        }
        if (nif == null) {
            System.err.println("No suitable interface found.");
            return "No suitable interface found.";
        }

        System.out.println("Using interface: " + nif.getName() + " -> " + nif.getDescription());

        // 2) get local IPv4 and prefix
        Inet4Address localAddr = null;
        short prefixLen = 24;
        for (PcapAddress pa : nif.getAddresses()) {
            if (pa.getAddress() instanceof Inet4Address) {
                localAddr = (Inet4Address) pa.getAddress();
                if (pa.getNetmask() instanceof Inet4Address) {
                    prefixLen = calcPrefixFromNetmask((Inet4Address) pa.getNetmask());
                }
                break;
            }
        }
        if (localAddr == null) {
            System.err.println("No IPv4 address on selected interface.");
            return "No IPv4 address on selected interface.";
        }
        System.out.println("Local IP: " + localAddr.getHostAddress() + "/" + prefixLen);

        // 3) build target IP list
        List<InetAddress> targets = buildTargets(localAddr, prefixLen);
        System.out.println("Targets: " + targets.size());

        // 4) open handle for sending/receiving
        PcapHandle handle = nif.openLive(SNAPLEN, PcapNetworkInterface.PromiscuousMode.PROMISCUOUS, READ_TIMEOUT);

        // 5) prepare local MAC
        MacAddress srcMac = MacAddress.getByAddress(nif.getLinkLayerAddresses().get(0).getAddress());
        InetAddress srcIp = localAddr;

        // 6) map to collect replies
        ConcurrentMap<String, String> results = new ConcurrentHashMap<>();

        // 7) setup a packet listener to capture ARP replies
        PacketListener listener = packet -> {
            if (packet.contains(ArpPacket.class)) {
                ArpPacket arp = packet.get(ArpPacket.class);
                if (arp.getHeader().getOperation().equals(ArpOperation.REPLY)) {
                    String ip = arp.getHeader().getSrcProtocolAddr().getHostAddress();
                    String mac = arp.getHeader().getSrcHardwareAddr().toString();
                    results.put(ip, mac);
                }
            }
        };

        int snapshot = SNAPLEN;
        // start capture in separate thread
        ExecutorService pool = Executors.newSingleThreadExecutor();
        Future<?> captureFuture = pool.submit(() -> {
            try {
                handle.loop(-1, listener);
            } catch (Exception e) {
                // ignore on shutdown
            }
        });

        // 8) craft and send ARP requests
        for (InetAddress target : targets) {
            if (target.equals(srcIp)) continue;
            MacAddress dstMac = MacAddress.ETHER_BROADCAST_ADDRESS;
            // Ethernet header
            EthernetPacket.Builder etherBuilder = new EthernetPacket.Builder();
            // ARP header
            ArpPacket.Builder arpBuilder = new ArpPacket.Builder();
            arpBuilder
                .hardwareType(ArpHardwareType.ETHERNET)
                .protocolType(EtherType.IPV4)
                .hardwareAddrLength((byte)6)
                .protocolAddrLength((byte)4)
                .operation(ArpOperation.REQUEST)
                .srcHardwareAddr(srcMac)
                .srcProtocolAddr((Inet4Address)srcIp)
                .dstHardwareAddr(MacAddress.getByName("00:00:00:00:00:00"))
                .dstProtocolAddr((Inet4Address) target);

            etherBuilder
                .dstAddr(dstMac)
                .srcAddr(srcMac)
                .type(EtherType.ARP)
                .payloadBuilder(arpBuilder)
                .paddingAtBuild(true);

            Packet p = etherBuilder.build();

            try {
                handle.sendPacket(p);
            } catch (Exception e) {
                // continue on failure
            }

            Thread.sleep(SEND_INTERVAL_MS);
        }

        // 9) wait some time for replies
        Thread.sleep(CAPTURE_TIMEOUT_MS);

        // 10) stop capture and cleanup
        handle.breakLoop();
        captureFuture.cancel(true);
        pool.shutdownNow();
        handle.close();

        // 11) print results (include IPs even if not found)
        System.out.println("Discovered (IP -> MAC):");
        for (InetAddress t : targets) {
            String ip = t.getHostAddress();
            String mac = results.getOrDefault(ip, "(no reply)");
            if (!mac.equals("(no reply)")) {
                System.out.printf("%s -> %s%n", ip, mac);
            }
        }

        System.out.println("Scan complete. Replies: " + results.size());

        long timeMillis = System.currentTimeMillis();
        System.out.println("Server time (ms): " + timeMillis);

        System.out.println("Human-readable: " + new java.util.Date(timeMillis));

        return localAddr.getHostAddress();
    }
    

    private static short calcPrefixFromNetmask(Inet4Address mask) {
        byte[] m = mask.getAddress();
        int bits = 0;
        for (byte b : m) {
            int ub = b & 0xFF;
            for (int i=7;i>=0;i--) {
                if (((ub >> i) & 1) == 1) bits++;
                else return (short)bits;
            }
        }
        return (short)bits;
    }

    private static List<InetAddress> buildTargets(Inet4Address local, short prefix) throws Exception {
        byte[] ip = local.getAddress();
        int ipInt = ((ip[0]&0xFF)<<24)|((ip[1]&0xFF)<<16)|((ip[2]&0xFF)<<8)|(ip[3]&0xFF);
        int mask = prefix==0?0:(int)(0xFFFFFFFF << (32 - prefix));
        int network = ipInt & mask;
        int broadcast = network | ~mask;
        List<InetAddress> list = new ArrayList<>();
        for (int candidate = network + 1; candidate < broadcast; candidate++) {
            if (candidate == ipInt) continue;
            byte[] b = new byte[] {
                (byte)((candidate >> 24) & 0xFF),
                (byte)((candidate >> 16) & 0xFF),
                (byte)((candidate >> 8) & 0xFF),
                (byte)(candidate & 0xFF)
            };
            list.add(InetAddress.getByAddress(b));
        }
        return list;
    }
}
