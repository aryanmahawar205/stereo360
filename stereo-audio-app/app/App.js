// App.js
import React, { useState } from 'react';
import { SafeAreaView, StyleSheet } from 'react-native';
import QRScannerScreen from './QRScanScreen';
import PlayerScreen from './PlayerScreen';

import apiService from './services/api';


// // App.js
import { createNativeStackNavigator } from "@react-navigation/native-stack";
import { NavigationContainer } from "@react-navigation/native";

import Index from "./Index";
// import QRScannerScreen from "./QRScannerScreen";

const Stack = createNativeStackNavigator();

function RootStack() {
  return (
    <Stack.Navigator initialRouteName="Index">
      <Stack.Screen name="Index" component={Index} />
      <Stack.Screen name="QRScannerScreen" component={QRScannerScreen} />
    </Stack.Navigator>
  );
}

export default function App() {
  return (
      <RootStack />
  );
}


// export default function App() {
//   const [connectionInfo, setConnectionInfo] = useState(null);
//   const [deviceInfo, setDeviceInfo] = useState(null);
//   const [currentScreen, setCurrentScreen] = useState('scan');

//   const handleQRScanned = async (connInfo) => {
//     try {
//       // Set API base URL
//       apiService.setBaseURL(connInfo.ip, connInfo.http_port);

//       // Register device
//       const devInfo = await apiService.registerDevice('My Phone');

//       // Save connection info
//       setConnectionInfo(connInfo);
//       setDeviceInfo(devInfo);

//       // Navigate to player
//       setCurrentScreen('player');

//     } catch (error) {
//       alert('Connection failed: ' + error.message);
//     }
//   };

//   return (
//     <SafeAreaView style={styles.container}>
//       {currentScreen === 'scan' && (
//         <QRScanScreen onScanSuccess={handleQRScanned} />
//       )}

//       {currentScreen === 'player' && (
//         <PlayerScreen
//           connectionInfo={connectionInfo}
//           deviceInfo={deviceInfo}
//         />
//       )}
//     </SafeAreaView>
//   );
// }

// const styles = StyleSheet.create({
//   container: {
//     flex: 1,
//   },
// });
