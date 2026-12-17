# Шаг 1. Соберите клиента с двумя режимами
import os
import json
import requests

REAL = os.getenv('REAL_LLM') == '1'   # исправлено: getenv возвращает строку, сравнение с 0 всегда давало False
MODEL = os.getenv('OLLAMA_MODEL', 'qwen2.5:0.5b')
URL = 'http://127.0.0.1:11434/api/chat'
# Задание 2: адрес подменяется переменной окружения, код править не нужно
if os.getenv('SIMULATE_FAILURE') == '1':
    URL = 'http://127.0.0.1:1/api/chat'

def ask(messages, temperature=0.2):
    payload = {'model': MODEL, 'messages': messages,
               'stream': False,
               'options': {'temperature': temperature, 'top_p': 0.9}}
    if not REAL:
        return {'message': {'content': '[ИМИТАЦИЯ] ' +
                    messages[-1]['content']}, 'mode': 'mock'}
    response = requests.post(URL, json=payload, timeout=90)
    response.raise_for_status()
    return response.json()

# Шаг 2. Сохраните историю
history = [{'role':'system','content':'Отвечай кратко.'}]
# Задание 1: в списке три вопроса, включая «Как сделать резервную копию?»
for question in ['Как сохранить игру?', 'А как загрузить её?', 'Как сделать резервную копию?']:
    history.append({'role':'user','content':question})
    try:
        data = ask(history)
        answer = data['message']['content']
        print(answer)
        history.append({'role':'assistant','content':answer})
    except (requests.RequestException, KeyError, ValueError) as e:
        history.pop()   # убираем вопрос без ответа, история не ломается
        print('Ошибка API:', type(e).__name__, '-', e)
        break
with open('dialog.json','w',encoding='utf-8') as f:
    json.dump({'mode':'real' if REAL else 'mock',
               'messages':history}, f, ensure_ascii=False, indent=2)
print('Сообщений:',len(history))

# Шаг 3. Проверьте параметры и формат
question = [{'role':'user','content':'Назови два способа учить Python.'}]
for temp in [0.2, 0.8]:
    try:
        data = ask(question, temp)
        print('temperature',temp, data['message']['content'])
    except (requests.RequestException, KeyError, ValueError):
        print('Нет корректного ответа сервера')
        break

# Мини-челлендж: пограничный случай — пустой вопрос
# Прогноз: mock вернёт '[ИМИТАЦИЯ] ' без ошибки, в мини-истории будет 3 сообщения
mini = [{'role':'system','content':'Отвечай кратко.'}, {'role':'user','content':''}]
try:
    data = ask(mini)
    answer = data['message']['content']
    mini.append({'role':'assistant','content':answer})
    print('Пустой вопрос ->', repr(answer))
except (requests.RequestException, KeyError, ValueError) as e:
    print('Ошибка на пустом вопросе:', type(e).__name__)
print('Сообщений в мини-истории:', len(mini))
