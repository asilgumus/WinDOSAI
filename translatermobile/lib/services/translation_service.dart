 import 'package:shared_preferences/shared_preferences.dart';
import 'package:translator/translator.dart';
import 'package:translation_app/utils/constants.dart'; // Kendi dosya yolunu kullan

class TranslationService {
  final _translator = GoogleTranslator();

  Future<String> translateText(
      String text, String sourceLanguage, String targetLanguage) async {
    try {
      final translation = await _translator.translate(
        text,
        from: sourceLanguage,
        to: targetLanguage,
      );
      return translation.text;
    } catch (e) {
      // Daha iyi hata yönetimi için özel bir exception sınıfı da kullanabilirsin
      throw Exception('Çeviri sırasında bir hata oluştu: $e');
    }
  }

  Future<(String, String)> loadLanguageSettings() async {
    final prefs = await SharedPreferences.getInstance();
    final sourceLanguage = prefs.getString('sourceLanguage') ?? Constants.defaultSourceLanguage;
    final targetLanguage = prefs.getString('targetLanguage') ?? Constants.defaultTargetLanguage;
    return (sourceLanguage, targetLanguage);
  }

  Future<void> saveLanguageSettings(String sourceLanguage, String targetLanguage) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString('sourceLanguage', sourceLanguage);
    await prefs.setString('targetLanguage', targetLanguage);
  }
}