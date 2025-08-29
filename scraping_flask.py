from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.common.exceptions import NoSuchElementException
from flask import Flask, jsonify
import sqlite3
import time

app = Flask(__name__)
@app.route('/quotes', methods=['GET'])
def get_quotes():   
    conn = sqlite3.connect('quotes.db')
    cur = conn.cursor()
    cur.execute('SELECT texto, autor, etiquetas FROM quotes')
    rows = cur.fetchall()
    conn.close()
    quotes_list = [{'texto': row[0], 'autor': row[1], 'etiquetas': row[2].split(', ')} for row in rows]
    return jsonify(quotes_list)
    if __name__ == '__main__':
        app.run(host = "0.0.0.0", port = 5000)

conn = sqlite3.connect('quotes.db')
cur = conn.cursor()
cur.execute('''
    CREATE TABLE IF NOT EXISTS quotes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        texto TEXT,
        autor TEXT,
        etiquetas TEXT
    )
''')

driver = webdriver.Chrome()
driver.get("https://quotes.toscrape.com/")

frases_extraidas = []

while len(frases_extraidas) < 20:
    quotes = driver.find_elements(By.CLASS_NAME, "quote")
    for quote in quotes:
        texto = quote.find_element(By.CLASS_NAME, "text").text.strip()
        autor = quote.find_element(By.CLASS_NAME, "author").text.strip()
        etiquetas = [tag.text for tag in quote.find_elements(By.CLASS_NAME, "tag")]
        print(f'Texto: {texto}\nAutor: {autor}\nEtiquetas: {", ".join(etiquetas)}\n')
        frases_extraidas.append((texto, autor, ', '.join(etiquetas)))
        if len(frases_extraidas) >= 20:
            break

    try:
        siguente = driver.find_element(By.LINK_TEXT, "Next")
        siguente.click()
        time.sleep(1)
    except NoSuchElementException:
        break

for texto, autor, etiquetas in frases_extraidas:
    cur.execute('INSERT INTO quotes (texto, autor, etiquetas) VALUES (?, ?, ?)', (texto, autor, etiquetas))


conn.commit()
conn.close()   
driver.quit()

print ("Proceso completado.")   