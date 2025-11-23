import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:translation_app/services/translation_service.dart'; // Doğru dosya yolunu kullan
import 'package:translation_app/utils/constants.dart'; // Doğru dosya yolunu kullan

class TranslationScreen extends StatefulWidget {
  const TranslationScreen({Key? key}) : super(key: key);

  @override
  _TranslationScreenState createState() => _TranslationScreenState();
}

class _TranslationScreenState extends State<TranslationScreen> {
  final _textController = TextEditingController();
  String _translatedText = '';
  final _translationService = TranslationService(); // Servis nesnesi
  String _sourceLanguage = Constants.defaultSourceLanguage; // Utils'den al
  String _targetLanguage = Constants.defaultTargetLanguage;


  @override
  void initState() {
    super.initState();
    _loadLanguageSettings(); // Dil ayarlarını yükle
  }

    Future<void> _loadLanguageSettings() async {
    final (source, target) = await _translationService.loadLanguageSettings();
    setState(() {
      _sourceLanguage = source;
      _targetLanguage = target;
    });
  }



  Future<void> _translate() async {
    if (_textController.text.isEmpty) {
      return;
    }

    try {
      final translatedText = await _translationService.translateText(
        _textController.text,
        _sourceLanguage,
        _targetLanguage,
      );
      setState(() {
        _translatedText = translatedText;
      });
    } catch (e) {
      setState(() {
        _translatedText = "Çeviri hatası: $e";
      });
    }
  }

  Future<void> _showLanguageSelectionDialog() async {
      String? newSource = _sourceLanguage;
    String? newTarget = _targetLanguage;

    await showDialog(
      context: context,
      builder: (context) {
        return AlertDialog(
          title: const Text('Dil Ayarları'),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              TextField(
                decoration: InputDecoration(labelText: 'Kaynak Dil (örneğin, en, auto)'),
                onChanged: (value) => newSource = value,
                controller: TextEditingController(text: _sourceLanguage),

              ),
              TextField(
                decoration: InputDecoration(labelText: 'Hedef Dil (örneğin, tr)'),
                onChanged: (value) => newTarget = value,
                controller: TextEditingController(text: _targetLanguage),
              ),
            ],
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.of(context).pop(),
              child: const Text('İptal'),
            ),
            TextButton(
              onPressed: () async{
                // Handle empty inputs and save

                newSource = (newSource == null || newSource!.isEmpty) ? Constants.defaultSourceLanguage : newSource;
                newTarget = (newTarget == null || newTarget!.isEmpty) ? Constants.defaultTargetLanguage : newTarget;

                await _translationService.saveLanguageSettings(newSource!, newTarget!);
                await _loadLanguageSettings(); // Ayarları kaydettikten sonra tekrar yükle
                Navigator.of(context).pop();
              },
              child: const Text('Kaydet'),
            ),
          ],
        );
      },
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Çeviri Ekranı'),
        actions: [
          IconButton(
            icon: const Icon(Icons.settings),
            onPressed: _showLanguageSelectionDialog,
          ),
        ],
      ),
      body: Padding(
        padding: const EdgeInsets.all(16.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            TextField(
              controller: _textController,
              decoration: const InputDecoration(
                labelText: 'Çevrilecek Metin',
                border: OutlineInputBorder(),
              ),
              maxLines: 3,
            ),
            const SizedBox(height: 20),
            ElevatedButton(
              onPressed: _translate,
              child: const Text('Çevir'),
            ),
            const SizedBox(height: 20),
            const Text(
              'Çeviri:',
              style: TextStyle(fontWeight: FontWeight.bold),
            ),
            const SizedBox(height: 10),
            Expanded(
              child: SingleChildScrollView(
                child: Text(_translatedText),
              ),
            ),
             const SizedBox(height: 10),
            Text("Kaynak Dil: $_sourceLanguage, Hedef Dil: $_targetLanguage", style: TextStyle(color: Colors.grey),),
          ],
        ),
      ),
    );
  }

  @override
  void dispose() {
    _textController.dispose();
    super.dispose();
  }
}