import 'dart:io';
import 'dart:convert';
import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:http/http.dart' as http;
import 'package:image_picker/image_picker.dart';
import 'package:google_mlkit_text_recognition/google_mlkit_text_recognition.dart';

void main() {
  runApp(const KfcTicketApp());
}

class KfcTicketApp extends StatelessWidget {
  const KfcTicketApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'KFC Ticket',
      theme: ThemeData(
        useMaterial3: true,
        colorScheme: ColorScheme.fromSeed(seedColor: Colors.red),
      ),
      home: const HomeScreen(),
    );
  }
}

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  File? _image;
  String _ocrText = '';

  String? restaurant;
  String? date;
  String? time;
  String? commande;
  String? check;
  String? restaurantCode;
  String? email;

  final ImagePicker _picker = ImagePicker();

  // ======================
  // IMAGE → OCR
  // ======================
  Future<void> _processImage(XFile? photo) async {
    if (photo == null) return;

    final imageFile = File(photo.path);

    setState(() {
      _image = imageFile;
      _ocrText = 'Analyse du ticket…';
      restaurant =
          date = time = commande = check = restaurantCode = email = null;
    });

    final inputImage = InputImage.fromFile(imageFile);
    final recognizer =
        TextRecognizer(script: TextRecognitionScript.latin);

    final result = await recognizer.processImage(inputImage);
    await recognizer.close();

    final clean = _cleanOcrText(result.text);
    final parsed = parseTicket(clean);

    setState(() {
      _ocrText = clean;
      restaurant = parsed['restaurant'];
      date = parsed['date'];
      time = parsed['time'];
      commande = parsed['commande'];
      check = parsed['check'];
      restaurantCode = parsed['restaurant_code'];
    });
  }

  Future<void> _takePhoto() async {
    await _processImage(
      await _picker.pickImage(source: ImageSource.camera, imageQuality: 85),
    );
  }

  Future<void> _pickFromGallery() async {
    await _processImage(
      await _picker.pickImage(source: ImageSource.gallery, imageQuality: 85),
    );
  }

  String _cleanOcrText(String text) {
    return text
        .replaceAll('\n', ' ')
        .replaceAll(RegExp(r'\s+'), ' ')
        .replaceAll('€', '')
        .trim();
  }

  void _editField(String title, String? value, Function(String) onSave) {
    final controller = TextEditingController(text: value ?? '');
    showDialog(
      context: context,
      builder: (_) => AlertDialog(
        title: Text(title),
        content: TextField(controller: controller, autofocus: true),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context),
            child: const Text('Annuler'),
          ),
          ElevatedButton(
            onPressed: () {
              onSave(controller.text.trim());
              Navigator.pop(context);
            },
            child: const Text('OK'),
          ),
        ],
      ),
    );
  }

  Widget _infoRow(String label, String? value, VoidCallback onEdit) {
    return ListTile(
      title: Text(label),
      subtitle: Text(value ?? 'Non détecté'),
      trailing: IconButton(
        icon: const Icon(Icons.edit),
        onPressed: onEdit,
      ),
    );
  }

  // ======================
  // VALIDATION + ENVOI
  // ======================
  Future<void> _validateAndSend() async {
    if ([restaurant, date, time, commande, check, restaurantCode, email]
        .any((e) => e == null || e!.isEmpty)) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Champs manquants')),
      );
      return;
    }

    final payload = {
      'restaurant': restaurant,
      'date': date,
      'time': time,
      'commande': commande,
      'check': check,
      'restaurant_code': restaurantCode,
      'email': email,
    };

    const url = 'http://192.168.1.33:8000/kfc';

    try {
      final response = await http.post(
        Uri.parse(url),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode(payload),
      );

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Envoyé (${response.statusCode})')),
      );
    } catch (_) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Backend non disponible')),
      );
    }
  }

  // ======================
  // UI
  // ======================
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('KFC Ticket')),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: const EdgeInsets.all(12),
          child: Column(
            children: [
              Row(
                children: [
                  Expanded(
                    child: ElevatedButton.icon(
                      icon: const Icon(Icons.camera_alt),
                      label: const Text('Photo'),
                      onPressed: _takePhoto,
                    ),
                  ),
                  const SizedBox(width: 12),
                  Expanded(
                    child: ElevatedButton.icon(
                      icon: const Icon(Icons.photo_library),
                      label: const Text('Galerie'),
                      onPressed: _pickFromGallery,
                    ),
                  ),
                ],
              ),

              if (_image != null) ...[
                const SizedBox(height: 12),
                Image.file(_image!, height: 200),
              ],

              const SizedBox(height: 16),

              Card(
                child: Column(
                  children: [
                    const ListTile(
                      title: Text(
                        'Données détectées',
                        style: TextStyle(fontWeight: FontWeight.bold),
                      ),
                    ),
                    _infoRow('Restaurant', restaurant,
                        () => _editField('Restaurant', restaurant,
                            (v) => setState(() => restaurant = v))),
                    _infoRow('Date', date,
                        () => _editField('Date', date,
                            (v) => setState(() => date = v))),
                    _infoRow('Heure', time,
                        () => _editField('Heure', time,
                            (v) => setState(() => time = v))),
                    _infoRow('Commande', commande,
                        () => _editField('Commande', commande,
                            (v) => setState(() => commande = v))),
                    _infoRow('Check', check,
                        () => _editField('Check', check,
                            (v) => setState(() => check = v))),
                    _infoRow('Code restaurant', restaurantCode,
                        () => _editField('Code restaurant', restaurantCode,
                            (v) => setState(() => restaurantCode = v))),
                    _infoRow('Email', email,
                        () => _editField('Email', email,
                            (v) => setState(() => email = v))),
                  ],
                ),
              ),

              const SizedBox(height: 16),

              ElevatedButton.icon(
                icon: const Icon(Icons.send),
                label: const Text('Valider & Envoyer'),
                onPressed: _validateAndSend,
              ),
            ],
          ),
        ),
      ),
    );
  }
}

/// ======================
/// PARSING OCR
/// ======================
Map<String, String> parseTicket(String text) {
  final Map<String, String> result = {};

  final restMatch =
      RegExp(r'kfc\s+[a-zA-ZÀ-ÿ]+', caseSensitive: false)
          .firstMatch(text);
  if (restMatch != null) result['restaurant'] = restMatch.group(0)!;

  final dateMatch =
      RegExp(r'\b\d{2}/\d{2}/\d{4}\b').firstMatch(text);
  if (dateMatch != null) result['date'] = dateMatch.group(0)!;

  final timeMatch =
      RegExp(r'\b(\d{1,2}):(\d{2})\s*(AM|PM)\b',
              caseSensitive: false)
          .firstMatch(text);
  if (timeMatch != null) {
    int h = int.parse(timeMatch.group(1)!);
    final m = timeMatch.group(2)!;
    if (timeMatch.group(3)!.toUpperCase() == 'PM' && h < 12) h += 12;
    result['time'] = '${h.toString().padLeft(2, '0')}:$m';
  }

  final checkMatch = RegExp(r'\b\d{6,}\b').firstMatch(text);
  if (checkMatch != null) result['check'] = checkMatch.group(0)!;

  final candidates = <int>[];
  for (final m in RegExp(r'\b\d{1,3}\b').allMatches(text)) {
    final v = int.parse(m.group(0)!);
    if (v >= 1 && v <= 60) candidates.add(v);
  }
  if (candidates.isNotEmpty) result['commande'] = candidates.last.toString();

  final codeMatch =
      RegExp(r'code\s*restaurant\s*[:\-]?\s*((?:\d\s*){6,10})',
              caseSensitive: false)
          .firstMatch(text);
  if (codeMatch != null) {
    result['restaurant_code'] =
        codeMatch.group(1)!.replaceAll(' ', '');
  }

  return result;
}
