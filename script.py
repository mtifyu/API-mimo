import os
import csv
import json
import time
from datetime import datetime
from typing import Dict, List
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

class MiMoClassifier:
    def __init__(self, api_key: str = None, model: str = "mimo-v2-flash"):
        self.api_key = api_key or os.getenv("MIMO_API_KEY")
        if not self.api_key:
            raise ValueError("API ключ не найден")
        
        self.model = model
        self.client = OpenAI(
            api_key=self.api_key,
            base_url="https://api.xiaomimimo.com/v1",
            timeout=120.0
        )
        print(f" MiMo API инициализирован (модель: {self.model})")

    def read_csv(self, filepath: str) -> List[Dict]:
        reviews = []
        with open(filepath, 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                reviews.append(row)
        return reviews

    def analyze_review(self, review_text: str, category: str = None) -> Dict:
        system_prompt = """You are MiMo, an AI assistant by Xiaomi.
Respond with ONLY a valid JSON object, no explanations or markdown."""

        user_prompt = f"""Review: {review_text}
Product Category: {category or "general"}

Analyze the review and return JSON with ONLY these 2 fields:
{{
    "sentiment": "positive" or "negative" or "neutral",
    "topic": "short 1-3 word phrase describing the main subject (e.g. 'battery life', 'shipping speed', 'sizing', 'app support', 'material quality')"
}}"""
        
        for attempt in range(3):
            try:
                completion = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    max_completion_tokens=100,
                    temperature=0.2
                )
                
                response = completion.choices[0].message.content.strip()
                
                for prefix in ['```json', '```']:
                    if response.lower().startswith(prefix):
                        response = response[len(prefix):].strip()
                response = response.removesuffix('```').strip()
                
                if not response:
                    raise ValueError("Пустой ответ")
                
                data = json.loads(response)
                
                if not all(k in data for k in ["sentiment", "topic"]):
                    raise ValueError("Отсутствуют поля")
                
                return {
                    "sentiment": str(data["sentiment"]).lower(),
                    "topic": str(data["topic"]).lower(),
                    "model": self.model
                }
                
            except (json.JSONDecodeError, ValueError) as e:
                print(f"  Попытка {attempt+1}/3: ошибка ответа ({type(e).__name__})")
                if attempt < 2:
                    time.sleep(2 ** attempt)
                else:
                    raise RuntimeError(f"Не удалось получить валидный JSON: {e}")
                    
            except Exception as e:
                print(f"  Попытка {attempt+1}/3: ошибка API ({type(e).__name__})")
                if attempt < 2:
                    time.sleep(2 ** attempt)
                else:
                    raise

    def process_reviews(self, reviews: List[Dict]) -> List[Dict]:
        results = []
        total = len(reviews)
        
        for idx, review in enumerate(reviews, 1):
            analysis = self.analyze_review(
                review.get('review_text', ''),
                review.get('product_category', '')
            )
            
            results.append({
                "id": review.get('id', idx),
                "review_text": review.get('review_text', ''),
                "product_category": review.get('product_category', ''),
                "sentiment": analysis['sentiment'],
                "topic": analysis['topic']
            })
            
            if idx < total:
                time.sleep(1.5)

        return results

    def save_to_csv(self, results: List[Dict], output_file: str):
        if not results:
            return
        
        fieldnames = [
            "id", "review_text", "product_category",
            "sentiment", "topic"
        ]
        
        with open(output_file, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(results)
        
        print(f" Результат сохранён в {output_file}")


def main():
    INPUT = "input_reviews.csv"
    OUTPUT_CSV = f"output_results.csv"
    
    try:
        clf = MiMoClassifier(model="mimo-v2-flash")
        reviews = clf.read_csv(INPUT)
        
        if not reviews:
            print(" Нет данных")
            return
        
        results = clf.process_reviews(reviews)
        clf.save_to_csv(results, OUTPUT_CSV)
        
    except FileNotFoundError as e:
        print(f"\n Файл не найден: {e}")
    except Exception as e:
        print(f"\n Ошибка: {e}")


if __name__ == "__main__":
    main()