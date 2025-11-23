import pandas as pd
from sklearn.model_selection import train_test_split
from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments
import torch
import numpy as np
from sklearn.preprocessing import LabelEncoder
import os
import json
import re
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

# nltk kütüphanesini indirin (ilk çalıştırmada)
# nltk.download('stopwords')
# nltk.download('wordnet')

# Veri Ön İşleme Fonksiyonu
def preprocess_text(text):
    text = re.sub(r'[^\w\s]', '', text)
    text = text.lower()
    words = text.split()
    stop_words = set(stopwords.words('english'))
    words = [word for word in words if word not in stop_words]
    lemmatizer = WordNetLemmatizer()
    words = [lemmatizer.lemmatize(word) for word in words]
    return ' '.join(words)

# 1. Veri Seti Hazırlığı
with open("cmd_description_dataset.json", 'r') as f:
    data = json.load(f)
data = pd.DataFrame(data)

# Veri Ön İşleme
data['description'] = data['description'].apply(preprocess_text)

# Label Encoding
label_encoder = LabelEncoder()
data['command_encoded'] = label_encoder.fit_transform(data['command'])

train_texts, test_texts, train_labels, test_labels = train_test_split(
    data["description"], data["command_encoded"], test_size=0.2, random_state=42
)

tokenizer = AutoTokenizer.from_pretrained("distilbert-base-uncased")
train_encodings = tokenizer(train_texts.tolist(), truncation=True, padding=True)
test_encodings = tokenizer(test_texts.tolist(), truncation=True, padding=True)

class Dataset(torch.utils.data.Dataset):
    def __init__(self, encodings, labels):
        self.encodings = encodings
        self.labels = labels

    def __getitem__(self, idx):
        item = {key: torch.tensor(val[idx]) for key, val in self.encodings.items()}
        item['labels'] = torch.tensor(self.labels[idx])
        return item

    def __len__(self):
        return len(self.labels)

train_dataset = Dataset(train_encodings, train_labels.tolist())
test_dataset = Dataset(test_encodings, test_labels.tolist())

# 2. Model Eğitimi (Kaydetme Eklenmiş)
model_path = "./saved_model"

if not os.path.exists(model_path):
    num_labels = len(data['command'].unique())
    model = AutoModelForSequenceClassification.from_pretrained("distilbert-base-uncased", num_labels=num_labels)

    training_args = TrainingArguments(
        output_dir='./results',
        num_train_epochs=10,
        per_device_train_batch_size=16,
        per_device_eval_batch_size=16,
        learning_rate=1e-5,
        weight_decay=0.01,
        logging_dir='./logs',
        evaluation_strategy="epoch",
        save_strategy="epoch",
        load_best_model_at_end=True,
    )

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=test_dataset
    )

    trainer.train()

    # Modeli Kaydet
    model.save_pretrained(model_path)
    tokenizer.save_pretrained(model_path)
    label_mapping = {str(label): command for label, command in zip(label_encoder.transform(data['command'].unique()), data['command'].unique())}
    with open(os.path.join(model_path, 'label_mapping.json'), 'w') as f:
        json.dump(label_mapping, f)
else:
    model = AutoModelForSequenceClassification.from_pretrained(model_path)
    tokenizer = AutoTokenizer.from_pretrained(model_path)
    with open(os.path.join(model_path, 'label_mapping.json'), 'r') as f:
        label_mapping = json.load(f)

# 3. Modelin Kullanımı
def predict_command(description):
    inputs = tokenizer(description, return_tensors="pt", truncation=True, padding=True)
    with torch.no_grad():
        outputs = model(**inputs)
        predictions = torch.argmax(outputs.logits, dim=-1).item()
    return label_mapping[str(predictions)]

description = "Ağ yapılandırmasını göster."
predicted_command = predict_command(description)
print(f"Tahmin edilen komut: {predicted_command}")

description2 = "Yeni bir dizin oluştur."
predicted_command2 = predict_command(description2)
print(f"Tahmin edilen komut: {predicted_command2}")

description3 = "Bir dosyayı sil."
predicted_command3 = predict_command(description3)
print(f"Tahmin edilen komut: {predicted_command3}")