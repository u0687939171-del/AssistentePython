import datetime
import wikipedia
import time
import random
import string
import requests
import re # Libreria per le espressioni regolari, utile per la conversione valuta

# --- CONFIGURAZIONE API (DEVI INSERIRE LE TUE CHIAVI QUI) ---

# 1. Chiave per la Conversione Valuta (da ExchangeRate-API)
VALUTA_API_KEY = "6762343963cacaec29e15c03" 
BASE_VALUTA_URL = f"https://v6.exchangerate-api.com/v6/{VALUTA_API_KEY}/latest/"

# 2. Chiave per le Notizie (da GNews API)
NOTIZIE_API_KEY = "99a7fe7cbfa85f9403d1639011dc457b"
# Utilizziamo l'API di GNews (se hai scelto questa)
NOTIZIE_URL = "https://gnews.io/api/v4/top-headlines" 

# --- MEMORIA ASSISTENTE ---
lista_personale = []
numero_segreto = None
tentativi_rimasti = 0

# Configurazione della lingua per Wikipedia
try:
    wikipedia.set_lang("it")
except Exception:
    pass


# --- FUNZIONI API (Connessione a siti esterni) ---

def converti_valuta(valore_str, da_valuta, a_valuta):
    try:
        valore = float(valore_str)
        da_valuta = da_valuta.upper()
        a_valuta = a_valuta.upper()
    except ValueError:
        return "Devi specificare un valore numerico valido."
        
    try:
        url = BASE_VALUTA_URL + da_valuta
        risposta = requests.get(url)
        risposta.raise_for_status()
        dati = risposta.json()
        
        if dati.get('result') == 'error':
             return f"Errore API valuta. Controlla che la tua chiave ('{VALUTA_API_KEY}') sia valida e che '{da_valuta}' sia un codice valuta supportato."

        tassi = dati['conversion_rates']
        
        if a_valuta not in tassi:
            return f"Codice valuta '{a_valuta}' non valido. Usa codici come USD, EUR, GBP."

        tasso = tassi[a_valuta]
        risultato = valore * tasso
        
        return f"**{valore:.2f} {da_valuta}** equivalgono a **{risultato:.2f} {a_valuta}** (Tasso: {tasso:.4f})"

    except requests.exceptions.RequestException:
        return "Errore di connessione al servizio di cambio valuta. Verifica la tua connessione o la chiave API."
    except Exception as e:
        return f"Si è verificato un errore durante la conversione: {e}"

def ottieni_notizie(lingua='it', numero=3):
    """Recupera i titoli delle notizie principali usando l'API di GNews."""
    
    lingua_mappa = {'it': 'it', 'italiane': 'it', 'usa': 'en', 'inglesi': 'en', 'germania': 'de'}
    lingua_codice = lingua_mappa.get(lingua, 'it')

    parametri = {
        'token': NOTIZIE_API_KEY,
        'lang': lingua_codice, 
        'max': numero
    }
    
    try:
        risposta = requests.get(NOTIZIE_URL, params=parametri)
        risposta.raise_for_status()
        dati = risposta.json()
        
        articoli = dati.get('articles', [])
        
        if not articoli:
            return f"Non ho trovato notizie per la lingua '{lingua_codice.upper()}'. Forse la chiave API non è valida o il limite gratuito è esaurito."
            
        output = f"📰 **Notizie Principali ({lingua_codice.upper()}):**\n"
        for i, articolo in enumerate(articoli, 1):
            titolo = articolo.get('title', 'Titolo non disponibile')
            fonte = articolo.get('source', {}).get('name', 'Fonte Sconosciuta')
            output += f"{i}. **{titolo}** (Fonte: {fonte})\n"
            
        return output
        
    except requests.exceptions.RequestException as e:
        return f"Errore di connessione all'API Notizie. ({e})"
    except Exception as e:
        return f"Si è verificato un errore: {e}"


# --- FUNZIONI DI UTILITÀ (Locali) ---

def genera_password(lunghezza=12):
    caratteri = string.ascii_letters + string.digits + string.punctuation
    password = [random.choice(c) for c in [string.ascii_lowercase, string.ascii_uppercase, string.digits, string.punctuation]]
    password += random.choices(caratteri, k=lunghezza - len(password))
    random.shuffle(password)
    return "".join(password)

def imposta_timer(secondi):
    try:
        secondi = int(secondi)
        if secondi <= 0:
            return "Il tempo deve essere positivo."
        tempo_fine = datetime.datetime.now() + datetime.timedelta(seconds=secondi)
        return f"Timer di **{secondi} secondi** impostato. Scadrà alle **{tempo_fine.strftime('%H:%M:%S')}**."
    except ValueError:
        return "Devi specificare un numero valido di secondi."

def ottieni_ora():
    return f"Sono le **{datetime.datetime.now().strftime('%H:%M:%S')}**."

def ottieni_data():
    return f"Oggi è **{datetime.date.today().strftime('%A, %d %B %Y')}**."

def calcola_espressione(espressione):
    try:
        risultato = eval(espressione)
        return f"Il risultato di **{espressione}** è: **{risultato}**"
    except (SyntaxError, NameError, TypeError):
        return "Errore nel calcolo. Usa solo numeri e operatori (+, -, *, /)."
    except ZeroDivisionError:
        return "Errore: Divisione per zero non consentita."

def cerca_wikipedia(query):
    try:
        riassunto = wikipedia.summary(query, sentences=2, auto_suggest=False)
        pagina = wikipedia.page(query, auto_suggest=False)
        return f"**{pagina.title}**\n\n{riassunto}\n\n[Leggi di più qui: {pagina.url}]"
    except wikipedia.exceptions.PageError:
        return f"Non ho trovato una pagina esatta per '{query}'."
    except wikipedia.exceptions.DisambiguationError as e:
        return f"Ci sono molte opzioni per '{query}'. Sii più specifico. Opzioni: {e.options[:3]}"
    except Exception:
        return "Si è verificato un errore durante la ricerca su Wikipedia."

def ottieni_meteo_simulato(citta):
    citta = citta.lower()
    if "roma" in citta:
        return "A Roma è parzialmente nuvoloso, 15°C. (Simulato)"
    elif "milano" in citta:
        return "A Milano è prevista pioggia, 10°C. (Simulato)"
    else:
        return f"Non ho dati meteo aggiornati per {citta}. Prova Roma o Milano (risposta simulata)."

def gestisci_lista(azione, elemento=None):
    global lista_personale
    
    if azione == "aggiungi" and elemento:
        lista_personale.append(elemento)
        return f"Ho aggiunto **{elemento}** alla tua lista."
    elif azione == "mostra":
        if not lista_personale: return "La tua lista è vuota."
        output = "Ecco i tuoi elementi:\n"
        for i, item in enumerate(lista_personale, 1): output += f"{i}. {item}\n"
        return output
    elif azione == "rimuovi":
        try:
            indice = int(elemento) - 1
            if 0 <= indice < len(lista_personale):
                elemento_rimosso = lista_personale.pop(indice)
                return f"Ho rimosso **{elemento_rimosso}** dalla tua lista."
            else:
                return "Numero non valido."
        except ValueError:
            return "Per rimuovere, devi specificare il numero (es. 'rimuovi 2')."
    return "Azione lista non riconosciuta."

def gioca(tentativo_str):
    global numero_segreto, tentativi_rimasti
    if numero_segreto is None: return "Il gioco non è attivo. Usa 'gioca' per iniziare."
    try: tentativo = int(tentativo_str)
    except ValueError: return "Inserisci un numero valido."
    
    tentativi_rimasti -= 1
    if tentativo == numero_segreto:
        risposta = f"🎉 **HAI INDOVINATO!** Il numero era {numero_segreto}."
        numero_segreto = None
        return risposta
    elif tentativi_rimasti == 0:
        risposta = f"❌ **Hai finito i tentativi!** Il numero segreto era {numero_segreto}."
        numero_segreto = None
        return risposta
    elif tentativo < numero_segreto:
        return f"Il tuo numero è troppo **basso**! Ti restano {tentativi_rimasti} tentativi."
    else:
        return f"Il tuo numero è troppo **alto**! Ti restano {tentativi_rimasti} tentativi."
    
def inizia_gioco():
    global numero_segreto, tentativi_rimasti
    numero_segreto = random.randint(1, 100)
    tentativi_rimasti = 7
    return f"Ok! Ho scelto un numero tra **1 e 100**. Hai **{tentativi_rimasti}** tentativi. Prova a indovinare!"


# --- FUNZIONE PRINCIPALE DI CHAT (Dispatcher) ---

def assistente_multiuso(domanda):
    global numero_segreto
    domanda = domanda.lower().strip()
    
    # Gestione prioritaria del Gioco
    if numero_segreto is not None and domanda.isdigit():
        return gioca(domanda)
    if "gioca" in domanda or "indovina numero" in domanda:
        return inizia_gioco()
        
    if "ciao" in domanda or "salve" in domanda:
        return "Ciao! Sono il tuo assistente avanzato. Digita 'aiuto' per vedere cosa posso fare."
    
    # --- Nuovi Comandi API ---
    
    elif "converti" in domanda or "cambio valuta" in domanda:
        # Espressione regolare per trovare pattern come "converti X valuta_A in valuta_B"
        match = re.search(r'converti\s+([\d\.]+)\s+([a-z]{3})\s+in\s+([a-z]{3})', domanda)
        if match:
            valore, da_valuta, a_valuta = match.groups()
            return converti_valuta(valore, da_valuta, a_valuta)
        return "Formato non valido. Prova: 'converti [valore] [valuta_da] in [valuta_a]', es. 'converti 100 eur in usd'."

    elif "notizie" in domanda or "articoli" in domanda:
        lingua = 'it' # Default
        if 'usa' in domanda or 'inglesi' in domanda: lingua = 'us'
        elif 'tedesche' in domanda or 'germania' in domanda: lingua = 'de'
        return ottieni_notizie(lingua)
        
    # --- Gestione Liste ---
    elif "aggiungi a lista" in domanda:
        elemento = domanda.split("aggiungi a lista", 1)[1].strip()
        return gestisci_lista("aggiungi", elemento) if elemento else "Cosa dovrei aggiungere?"
    elif "mostra lista" in domanda:
        return gestisci_lista("mostra")
    elif "rimuovi" in domanda and domanda.split()[-1].isdigit():
        return gestisci_lista("rimuovi", domanda.split()[-1])
    
    # --- Informazioni Base/Utilità ---
    elif "che ore sono" in domanda or "ora attuale" in domanda:
        return ottieni_ora()
    elif "che giorno è" in domanda or "che data è" in domanda:
        return ottieni_data()
    elif "meteo" in domanda or "previsioni" in domanda:
        parole = domanda.split()
        citta = [p for p in parole if len(p) > 2 and p not in ['il', 'di', 'a', 'per']]
        return ottieni_meteo_simulato(" ".join(citta) if citta else "sconosciuta")
    elif "password" in domanda or "crea chiave" in domanda:
        return f"Ecco una password sicura: **{genera_password()}**"
    elif "timer" in domanda or "imposta sveglia" in domanda:
        parti = domanda.split()
        secondi_str = next((p for p in parti if p.isdigit()), None)
        return imposta_timer(secondi_str) if secondi_str else "Quanti secondi?"
    
    # --- Wikipedia/Calcoli ---
    elif "cerca" in domanda or "cos'è" in domanda or "dimmi di" in domanda:
        query = domanda.split("cerca", 1)[1].strip() if "cerca" in domanda else \
                (domanda.split("dimmi di", 1)[1].strip() if "dimmi di" in domanda else \
                (domanda.split("cos'è", 1)[1].strip() if "cos'è" in domanda else ""))
        return cerca_wikipedia(query) if query else "Cosa dovrei cercare?"
            
    elif any(op in domanda for op in ['+', '-', '*', '/', 'calcola', 'quanto fa']):
        espressione = domanda.split("calcola", 1)[1].strip().replace(' ', '') if "calcola" in domanda else \
                      re.search(r'[\d\+\-\*/\(\)\.\s]+', domanda).group(0).replace(' ', '') # Estrazione calcolo
        return calcola_espressione(espressione)
        
    # --- Comando Guida ---
    elif "aiuto" in domanda or "comandi" in domanda:
        return (
            "Ecco i comandi disponibili:\n"
            "* **API Esterni (Richiede Chiavi):**\n"
            "  * **Valuta:** 'converti 50 eur in usd'\n"
            "  * **Notizie:** 'notizie italiane' / 'notizie usa'\n"
            "* **Utilità e Informazioni:**\n"
            "  * **Data/Ora:** 'Che ore sono', 'Che giorno è'\n"
            "  * **Calcolo:** 'calcola 5*10+2'\n"
            "  * **Ricerca:** 'cerca la luna', 'cos'è la gravità'\n"
            "  * **Password:** 'crea password'\n"
            "  * **Timer:** 'imposta timer 30' (in secondi)\n"
            "  * **Meteo:** 'meteo Roma' (simulato)\n"
            "* **Liste e Gioco:**\n"
            "  * **Liste:** 'aggiungi a lista latte', 'mostra lista', 'rimuovi 1'\n"
            "  * **Gioco:** 'gioca' (per indovinare il numero)"
        )
    
    else:
        return "Non ho capito. Digita 'aiuto' per vedere tutti i comandi."


import streamlit as st

# (Metti qui tutto il codice completo dell'assistente,
#  dall'import fino a tutte le definizioni delle funzioni,
#  esattamente come le hai ora.)

# --- INTERFACCIA WEB CON STREAMLIT ---

def main():
    # Imposta la configurazione della pagina web
    st.set_page_config(page_title="Assistente Multiuso", layout="centered")
    st.title("🤖 Assistente Multiuso 🚀")
    
    # Inizializza la cronologia della chat
    if "messages" not in st.session_state:
        st.session_state.messages = []
        # Primo messaggio di benvenuto
        st.session_state.messages.append({"role": "assistant", "content": "Ciao! Sono il tuo assistente avanzato. Digita 'aiuto' per vedere i comandi."})

    # Mostra i messaggi precedenti nella chat
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Gestisce il nuovo input dell'utente
    if user_input := st.chat_input("Cosa posso fare per te?"):
        
        # Aggiunge il messaggio dell'utente alla cronologia
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)
        
        # Genera la risposta usando la tua funzione assistente_multiuso
        with st.chat_message("assistant"):
            with st.spinner("Sto pensando..."):
                response = assistente_multiuso(user_input)
                st.markdown(response)
        
        # Aggiunge la risposta dell'assistente alla cronologia
        st.session_state.messages.append({"role": "assistant", "content": response})

if __name__ == '__main__':
    main()