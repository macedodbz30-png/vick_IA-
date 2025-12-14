import streamlit as st
from openai import OpenAI
import datetime
import os
from dotenv import load_dotenv
import streamlit.components.v1 as components


# Configuração da página
st.set_page_config(
    page_title="VICK IA - Assistente Virtual",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Estilo CSS personalizado
st.markdown("""
    <style>
    .main {
        padding: 2rem;
    }
    .stApp {
        background-color: #1e1e1e;
        color: white;
    }
    div[data-testid="stToolbar"] {
        background-color: #1e1e1e;
    }
    /* Estilo para o título */
    h1, h2, h3 {
        color: #ffffff !important;
    }
    /* Botões padrão */
    button {
        background-color: #2b5d8c !important;
        color: white !important;
    }
    button:hover {
        background-color: #3a7ab8 !important;
    }
    </style>
""", unsafe_allow_html=True)

# Cabeçalho
col1, col2, col3 = st.columns([1,2,1])
with col2:
    st.title(" VICK IA - Sua Assistente Virtual")
    st.markdown("---")

# Inicialização das variáveis de sessão
if 'lista_mensagens' not in st.session_state:
    st.session_state['lista_mensagens'] = []
if 'temperatura' not in st.session_state:
    st.session_state['temperatura'] = 0.7
if 'modo' not in st.session_state:
    st.session_state['modo'] = 'Assistente Geral'
if 'max_tokens' not in st.session_state:
    st.session_state['max_tokens'] = 2000

# Configuração da Barra Lateral
with st.sidebar:
    st.image("https://raw.githubusercontent.com/streamlit/streamlit/develop/examples/streamlit_app_example/streamlit-mark-color.png", width=100)
    st.title("Configurações")
    
    # Seleção de Modo
    modo = st.selectbox(
        "Escolha o modo de conversa",
        ["Assistente Geral", "Especialista em Programação", "Analista de Dados", "Escritor Criativo","Amiga Próximo"],
    )
    
    # Estatísticas da Conversa
    with st.expander("📊 Estatísticas da Conversa"):
        num_mensagens = len(st.session_state['lista_mensagens'])
        st.write(f"Total de mensagens: {num_mensagens}")
        if num_mensagens > 0:
            msgs_usuario = len([m for m in st.session_state['lista_mensagens'] if m['role'] == 'user'])
            st.write(f"Mensagens suas: {msgs_usuario}")
            st.write(f"Respostas da IA: {num_mensagens - msgs_usuario}")
    
    # Botões de Ação
    if st.button("🗑️ Limpar"):
        st.session_state['lista_mensagens'] = []
        st.rerun()
    
    # Exportar Conversa
    if st.session_state['lista_mensagens']:
        if st.button("💾 Exportar Conversa"):
            conversa_text = ""
            for msg in st.session_state['lista_mensagens']:
                role = "Você" if msg['role'] == 'user' else "VICK IA"
                conversa_text += f"{role}: {msg['content']}\n\n"
            
            st.download_button(
                label="📥 Baixar arquivo de texto",
                data=conversa_text,
                file_name=f"conversa_vick_ia_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
    
    st.divider()
    st.markdown("**Sobre VICK IA**")
    st.markdown("""
        - Versão: 1.0.0
        - Modelo: GPT-4
        - Desenvolvido por [Macedo] 
    """)

# Atualizar variáveis de sessão
st.session_state['modo'] = modo

# carregar .env se existir
load_dotenv()

# Configuração do modelo OpenAI (usa variável de ambiente `OPENAI_API_KEY`)
api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    st.error("Variável de ambiente OPENAI_API_KEY não encontrada. Defina sua chave antes de executar (veja .env.example).")
    st.stop()

modelo = OpenAI(api_key=api_key)

# Exibir histórico de mensagens como balões (HTML/CSS) — interativos
def _html_escape(text: str) -> str:
        return (
                text.replace("&", "&amp;")
                        .replace("<", "&lt;")
                        .replace(">", "&gt;")
                        .replace('"', "&quot;")
                        .replace("'", "&#39;")
                        .replace("\n", "<br>")
        )

messages_html = ""
for mensagem in st.session_state['lista_mensagens']:
    role = mensagem.get('role', 'user')
    content = _html_escape(mensagem.get('content', ''))
    time = mensagem.get('time', '')
    if role == 'user':
        messages_html += (
            "<div class='bubble user'><div class='meta'><span class='avatar'>Você</span>"
            f"<span class='time'>{time}</span></div>"
            f"<div class='bubble-text'>{content}</div>"
            f"<button class='copy' data-text='{content}' title='Copiar'>📋</button>"
            "</div>"
        )
    else:
        messages_html += (
            "<div class='bubble assistant'>"
            f"<button class='copy' data-text='{content}' title='Copiar'>📋</button>"
            "<div class='meta'><span class='avatar'>VICK</span>"
            f"<span class='time'>{time}</span></div>"
            f"<div class='bubble-text'>{content}</div>"
            "</div>"
        )

full_html = (
    "<html><head><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
    "<style>"
    " .chat-area { max-height:70vh; overflow:auto; padding:12px; }"
    " .bubble { display:flex; flex-direction:column; gap:6px; max-width:85%; margin:10px; padding:10px 14px; border-radius:16px; box-shadow:0 1px 2px rgba(0,0,0,0.25); word-break:break-word; }"
    " .bubble.user { margin-left:auto; background:#2b5d8c; color:white; border-bottom-right-radius:6px; }"
    " .bubble.assistant { margin-right:auto; background:#2d2d2d; color:#ddd; border-bottom-left-radius:6px; }"
    " .bubble-text { white-space: pre-wrap; font-size:15px; line-height:1.45 }"
    " .meta { display:flex; align-items:center; gap:8px; font-size:12px; opacity:0.9 }"
    " .avatar { background:rgba(255,255,255,0.06); padding:6px 8px; border-radius:12px; font-weight:600 }"
    " .time { color:rgba(255,255,255,0.6); margin-left:6px; }"
    " .copy { background:transparent; border:none; cursor:pointer; color:inherit; font-size:14px; align-self:flex-end }"
    " @media(max-width:600px){ .bubble{max-width:95%; padding:10px} .chat-area{padding:8px} }"
    "</style></head><body>"
    "<div class='chat-area' id='chatArea'>"
    + messages_html +
    "</div>"
    "<script>"
    "(function(){var copyBtns=document.querySelectorAll('.copy');for(var i=0;i<copyBtns.length;i++){(function(b){b.addEventListener('click',function(){var t=b.getAttribute('data-text')||'';navigator.clipboard.writeText(t).then(function(){var prev=b.textContent;b.textContent='✅';setTimeout(function(){b.textContent=prev;},900);});});})(copyBtns[i]);}var a=document.getElementById('chatArea');if(a){a.scrollTop=a.scrollHeight;}})();"
    "</script></body></html>"
)

components.html(full_html, height=600)

# Capturar entrada do usuário
mensagem_usuario = st.chat_input('Digite sua mensagem e pressione Enter...')

# Detectar envio de texto (pressione Enter no campo)
if mensagem_usuario:
    mensagem = {'role': 'user', 'content': mensagem_usuario, 'time': datetime.datetime.now().strftime('%H:%M')}
    st.session_state['lista_mensagens'].append(mensagem)

    # Indicador de processamento
    with st.spinner('VICK IA está pensando...'):
        # Preparar o contexto baseado no modo selecionado
        contexto_modo = {
            "Assistente Geral": "Você é um assistente virtual prestativo e amigável.",
            "Especialista em Programação": "Você é um especialista em programação. Forneça respostas técnicas detalhadas e exemplos de código quando apropriado.",
            "Analista de Dados": "Você é um analista de dados experiente. Foque em análises, estatísticas e visualização de dados.",
            "Escritor Criativo": "Você é um escritor criativo. Seja mais expressivo e use linguagem mais elaborada em suas respostas.",
            "Amiga Próximo": "Você é uma amiga próxima e empática. Seja afetuosa, atenciosa e pessoal nas suas respostas, como se falasse com uma amiga de confiança."
        }

        # Adicionar contexto do modo ao início da conversa
        mensagens_contexto = [
            {"role": "system", "content": contexto_modo[st.session_state['modo']]} 
        ] + st.session_state['lista_mensagens']

        # Resposta da IA com configurações personalizadas
        resposta_modelo = modelo.chat.completions.create(
            messages=mensagens_contexto,
            model='gpt-3.5-turbo',
            temperature=0.7,
            max_tokens=2000
        )
        resposta_ia = resposta_modelo.choices[0].message.content

        # Registrar a resposta da IA no histórico (renderizada pelos balões HTML)
        mensagem_ia = {'role': 'assistant', 'content': resposta_ia, 'time': datetime.datetime.now().strftime('%H:%M')}
        st.session_state['lista_mensagens'].append(mensagem_ia)
    
    st.rerun()

# Botão para limpar o histórico
if st.session_state['lista_mensagens']:
    if st.button("linpar"):
        st.session_state['lista_mensagens'] = []

        st.rerun()
