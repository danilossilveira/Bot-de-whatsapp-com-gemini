import os
import requests
import google.generativeai as genai
from flask import Flask, request, jsonify
from dotenv import load_dotenv
load_dotenv()
genai.configure(api_key="CHAVE DO GEMINI")
model = genai.GenerativeModel(
    model_name="gemini-2.5-flash",
    system_instruction="Você é um assistente prestativo e amigável chamado 'GeminiBot'. Responda de forma clara e objetiva, e use emojis nas respostas."
)
app = Flask(__name__)
chats_em_andamento = {}

def processar_ia(id_usuario, texto_usuario):
    if id_usuario not in chats_em_andamento:
        chats_em_andamento[id_usuario] = model.start_chat(history=[])
    
    chat = chats_em_andamento[id_usuario]
    response = chat.send_message(texto_usuario)
    return response.text

def enviar_whatsapp(numero, texto):
    url = "https://gate.whapi.cloud/messages/text"
    
    payload = {
        "to": numero,
        "body": texto,
        "typing_time": 0
    }
    headers = {
        "accept": "application/json",
        "content-type": "application/json",
        "Authorization": "Bearer CHAVE DO WHAPI"
    }
    try:
        response = requests.post(url, json=payload, headers=headers)
        print(f"--- Informações de envio ---")
        print(f"Enviando para: {numero}")
        print(f"Status API: {response.status_code}")
        print(f"Resposta API: {response.text}")
        return response.status_code
    except Exception as e:
        print(f"Erro ao tentar enviar: {e}")
        return None

@app.route('/webhook/messages/post', methods=['POST'])
def webhook():
    data = request.json
    try:
        if 'messages' in data and len(data['messages']) > 0:
            msg = data['messages'][0]
            if msg.get('from_me'):
                return "OK", 200              
            texto_usuario = msg.get('text', {}).get('body')
            numero_usuario = msg.get('from')
            
            if texto_usuario:
                resposta = processar_ia(numero_usuario, texto_usuario)
                enviar_whatsapp(numero_usuario, resposta)
    except Exception as e:
        print(f"ERRO AQUI: {e}")        
    return "OK", 200

if __name__ == '__main__':
    app.run(port=5000, debug=True)


    #LEMBRAR DE COMENTAR O CÓDIGO