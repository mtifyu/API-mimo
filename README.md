# Задание 2 (Классификация отзывов)

## Что делает скрипт
1. Читает отзывы из input_reviews.csv
2. Отправляет каждый в Xiaomi MiMo API (модель: mimo-v2-flash)
3. Получает тональность и тему
4. Сохраняет результат в output_results.csv

## Запуск
1. Установить: `pip install openai python-dotenv`
2. Создать файл .env: `MIMO_API_KEY=sk-s081hgs7zypvxtd4eatzjvbv5k5qlnw4q4uur4yanzpfta2l`
3. Подготовить файл input_reviews.csv
4. Запустить: `python script.py`

## Формат входного CSV
id,review_text,product_category
1,"This laptop is amazing! Fast and reliable.",electronics
2,"Shipping was slow, but product is okay.",general
3,"Terrible quality, broke after a week.",electronics

## Формат выходного CSV
id,review_text,product_category,sentiment,topic
1,"This laptop is amazing! Fast and reliable.",electronics,positive,features
2,"Shipping was slow, but product is okay.",general,neutral,shipping
3,"Terrible quality, broke after a week.",electronics,negative,quality