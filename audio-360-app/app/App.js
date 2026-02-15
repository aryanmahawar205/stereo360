// App.js
import React from "react";
import { createNativeStackNavigator } from "@react-navigation/native-stack";

import Index from "./Index";
import QRScannerScreen from "./QRScannerScreen";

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
