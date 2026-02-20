import { Buffer } from 'buffer';
import process from 'process';
global.Buffer = Buffer;
global.process = process;

import mqtt from 'mqtt';
import React, { useEffect, useState } from 'react';
import { Button, Text, View, StyleSheet } from 'react-native';
import {useNavigation} from '@react-navigation/native';


export default function Index({route}) {
  const navigation = useNavigation();
  const [message, setMessage] = useState('Scan a QR code to connect');
  const topic = 'test/topic';
  const qrData = route?.params?.qrData ?? null;

  useEffect(() => {
    // Only connect if qrData is available
    if (!qrData) {
      setMessage('Scan a QR code to connect');
      return;
    }

    console.log('Setting up MQTT client...');
    console.log('QR Data:', qrData);
    // const BROKER = 'ws://'+qrData;
    // const client = mqtt.connect(BROKER, {
    //   clientId: 'rn_' + Math.random().toString(16).slice(2, 8),
    //   keepalive: 30,
    //   reconnectPeriod: 2000,
    //   connectTimeout: 10_000,
    // });

    let publishInterval;

    // client.on('connect', () => {
    //   console.log('MQTT connected');
    //   setMessage('Connected to MQTT broker');
    //   client.subscribe(topic, (err) => {
    //     if (err) {
    //       console.error('Subscribe error:', err);
    //     } else {
    //       console.log('Subscribed to', topic);
    //     }
    //   });
    // });

    // client.on('reconnect', () => {
    //   console.log('Reconnecting...');
    //   setMessage('Reconnecting...');
    // });

    // client.on('close', () => {
    //   console.log('Connection closed');
    //   setMessage('Connection closed');
    // });

    // client.on('offline', () => {
    //   console.log('Client offline');
    //   setMessage('Client offline');
    // });

    // client.on('error', (err) => {
    //   console.error('MQTT error', err);
    //   setMessage(`${err && err.message ? err.message : 'Connection error'}`);
    // });

    // client.on('message', (t, msg) => {
    //   const s = msg.toString();
    //   console.log('Received:', s);
    //   setMessage(`${s}`);
    // });

    return () => {
      if (publishInterval) {
        clearInterval(publishInterval);
      }
      try { client.end(true); } catch (e) {/* ignore */ }
    };
  }, [qrData]);
  return (
    <>
       <View style={styles.container}>
      <Text style={styles.title}>Index Screen</Text>

      <Button
        title="Open QR Scanner"
        onPress={() => navigation.navigate("QRScannerScreen")}
      />

      {qrData && (
        <View style={styles.resultBox}>
          <Text style={styles.label}>Scanned QR Data:</Text>
          <Text style={styles.data}>{qrData}</Text>
        </View>
      )}
    </View>
      <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center' }}>
        <Text style={{ fontSize: 20 }}>{message}</Text>
      </View>
    </>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, padding: 16, justifyContent: "center" },
  title: { fontSize: 22, marginBottom: 16, textAlign: "center" },
  resultBox: {
    marginTop: 24,
    padding: 12,
    borderWidth: 1,
    borderRadius: 8,
  },
  label: { fontWeight: "bold", marginBottom: 4 },
  data: { fontSize: 16 },
});