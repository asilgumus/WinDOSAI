import 'package:flutter/material.dart';
import 'package:translation_app/screens/translation_screen.dart'; // Kendi dosya yolunu kullan

void main() {
  runApp(const TranslationApp());
}

class TranslationApp extends StatelessWidget {
  const TranslationApp({Key? key}) : super(key: key);

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'Çeviri Uygulaması',
      theme: ThemeData(
        primarySwatch: Colors.blue, // Ana renk paleti
        useMaterial3: true,       // Material 3 tasarımını kullan
        // İsteğe bağlı: Daha fazla tema özelleştirmesi
        // appBarTheme: AppBarTheme(
        //   backgroundColor: Colors.blue[700],
        //   titleTextStyle: TextStyle(color: Colors.white, fontSize: 20),
        // ),
        // elevatedButtonTheme: ElevatedButtonThemeData(
        //   style: ElevatedButton.styleFrom(
        //     backgroundColor: Colors.blue,
        //     foregroundColor: Colors.white,
        //   ),
        // ),
      ),
      home: const TranslationScreen(), // Ana ekran olarak TranslationScreen'i ayarla
      debugShowCheckedModeBanner: false, // Debug banner'ını kaldır
    );
  }
}