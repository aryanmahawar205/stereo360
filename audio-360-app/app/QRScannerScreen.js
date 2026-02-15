// QRScannerScreen.js
import React, { useState } from "react";
import { View, Text, StyleSheet } from "react-native";
import { CameraView, useCameraPermissions } from "expo-camera";

export default function QRScannerScreen({ navigation }) {
  const [permission, requestPermission] = useCameraPermissions();
  const [scanned, setScanned] = useState(false);

  if (!permission) {
    return <View />;
  }

  if (!permission.granted) {
    return (
      <View style={styles.center}>
        <Text style={{ marginBottom: 10 }}>Camera permission is needed.</Text>
        <Text onPress={requestPermission} style={styles.permissionBtn}>
          Grant Permission
        </Text>
      </View>
    );
  }

  const handleCodeScanned = ({ data }) => {
    if (scanned) return;
    setScanned(true);

    // ✅ Send data back to Index screen
    navigation.navigate("Index", { qrData: data });
  };

  return (
    <View style={styles.container}>
      <CameraView
        style={StyleSheet.absoluteFillObject}
        barcodeScannerSettings={{
          barcodeTypes: ["qr"], // scan only QR codes
        }}
        onBarcodeScanned={scanned ? undefined : handleCodeScanned}
      />

      {scanned && (
        <Text style={styles.scanAgain} onPress={() => setScanned(false)}>
          Tap to Scan Again
        </Text>
      )}
    </View>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  center: {
    flex: 1,
    justifyContent: "center",
    alignItems: "center",
  },
  permissionBtn: {
    padding: 10,
    backgroundColor: "#000",
    color: "#fff",
    borderRadius: 6,
  },
  scanAgain: {
    position: "absolute",
    bottom: 40,
    alignSelf: "center",
    padding: 10,
    backgroundColor: "#000",
    color: "#fff",
    borderRadius: 6,
  },
});
