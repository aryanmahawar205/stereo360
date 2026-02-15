package com.audio360;

import com.google.zxing.BarcodeFormat;
import com.google.zxing.EncodeHintType;
import com.google.zxing.MultiFormatWriter;
import com.google.zxing.WriterException;
import com.google.zxing.client.j2se.MatrixToImageWriter;
import com.google.zxing.common.BitMatrix;

import java.io.IOException;
import java.nio.file.FileSystems;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;

public class QRGenerator {

    public static void main(String[] args) {
        ArpScanner scanner = new ArpScanner();
        String localIpString = "";
        try {
            localIpString = scanner.ScanArp(args);
            System.out.println("ARP Scan Result: " + localIpString);
        } catch (Exception e) {
            e.printStackTrace();
        }
        String brokerPort = "8082";
        String data = localIpString + ":" + brokerPort;
        
        // Output file path
        String filePath = "qrcode.png";

        // QR code properties
        int width = 300;
        int height = 300;
        String imageFormat = "PNG";

        try {
            generateQR(data, filePath, width, height, imageFormat);
            System.out.println("QR Code created at: " + filePath);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    public static void generateQR(String data, String filePath,
                                  int width, int height, String imageFormat)
            throws WriterException, IOException {

        // Optional encoding hints
        Map<EncodeHintType, Object> hints = new HashMap<>();
        hints.put(EncodeHintType.CHARACTER_SET, "UTF-8");
        hints.put(EncodeHintType.MARGIN, 1); // default is 4

        BitMatrix matrix = new MultiFormatWriter().encode(
                data,
                BarcodeFormat.QR_CODE,
                width,
                height,
                hints
        );

        Path path = FileSystems.getDefault().getPath(filePath);
        MatrixToImageWriter.writeToPath(matrix, imageFormat, path);
    }
}
