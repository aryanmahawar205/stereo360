import React from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';

// Import screens
import QRScanScreen from './src/screens/QRScanScreen';
import PlayerScreen from './src/screens/PlayerScreen';

const Stack = createNativeStackNavigator();

export default function App() {
  return (
    <NavigationContainer>
      <Stack.Navigator 
        initialRouteName="QRScan"
        screenOptions={{
          headerShown: false, // Hide header for cleaner look
        }}
      >
        <Stack.Screen 
          name="QRScan" 
          component={QRScanScreen}
          options={{ title: 'Scan QR Code' }}
        />
        <Stack.Screen 
          name="Player" 
          component={PlayerScreen}
          options={{ title: 'Audio Player' }}
        />
      </Stack.Navigator>
    </NavigationContainer>
  );
}