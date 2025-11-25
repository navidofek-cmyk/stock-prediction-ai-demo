# 🚀 Jak spustit Stock Prediction Demo - Návod pro začátečníky

> **Pro děti 10 let a starší** 🎯  
> Naučíš se spustit vlastní AI aplikaci pro predikci cen akcií!

---

## 📋 Co budeš potřebovat

1. **Počítač s Windows** 💻
2. **Docker Desktop** - program pro běh aplikací v "krabičkách"
3. **10 minut času** ⏱️

---

## 🌳 Struktura projektu (Vývojový strom)

Takto vypadá složka s projektem - každý soubor má svůj účel:

```
📁 aicpp01/                          ← Hlavní složka projektu
│
├── 📄 docker-compose.yml            ← Návod pro Docker jak spustit všechny služby
├── 📄 README.md                     ← Technický popis (pro dospělé)
├── 📄 GETTING_STARTED.md            ← Tento návod (pro tebe!)
├── 📄 .gitignore                    ← Co NEukládat do Gitu
│
├── 📁 python_agent/                 ← 🐍 PYTHON AI AGENT (Mozek projektu)
│   ├── 📄 Dockerfile                ← Návod jak postavit Python krabičku
│   ├── 📄 requirements.txt          ← Seznam Python knihoven
│   │
│   ├── 📄 main.py                   ← 🚪 Hlavní vstup (REST API)
│   ├── 📄 agent.py                  ← 🧠 Orchestrátor (řídí trénink & predikci)
│   ├── 📄 data_downloader.py        ← 📊 Stahování dat / generování demo dat
│   ├── 📄 feature_engineering.py    ← ⚙️ Vytváří technické indikátory (MA, volatility)
│   ├── 📄 model_trainer.py          ← 🎓 Trénuje Random Forest model
│   ├── 📄 logger_config.py          ← 📝 Nastavení logování
│   │
│   ├── 📁 tests/                    ← 🧪 Testy (ověřují že vše funguje)
│   │   ├── test_agent.py
│   │   ├── test_data_downloader.py
│   │   ├── test_endpoints.py
│   │   ├── test_feature_engineering.py
│   │   └── test_model_trainer.py
│   │
│   ├── 📁 models/                   ← 💾 Sem se ukládají natrénované modely
│   │   └── (AAPL_model.pkl, MSFT_model.pkl...)
│   │
│   └── 📄 README.md                 ← Dokumentace Python agenta
│
├── 📁 js_client/                    ← 🟨 JAVASCRIPT CLIENT (Prostředník)
│   ├── 📄 Dockerfile                ← Návod jak postavit Node.js krabičku
│   ├── 📄 package.json              ← Seznam JavaScript knihoven
│   │
│   ├── 📄 index.js                  ← 🚪 Hlavní Express.js server
│   ├── 📄 logger.js                 ← 📝 Logování pro JavaScript
│   │
│   ├── 📁 tests/                    ← 🧪 Testy
│   │   ├── index.test.js
│   │   ├── logger.test.js
│   │   └── integration.test.js
│   │
│   └── 📄 README.md                 ← Dokumentace JS klienta
│
└── 📁 cpp_client/                   ← ⚙️ C++ CLIENT (Rychlý prostředník)
    ├── 📄 Dockerfile                ← Návod jak postavit C++ krabičku
    ├── 📄 CMakeLists.txt            ← Návod jak zkompilovat C++ kód
    │
    ├── 📄 main.cpp                  ← 🚪 Hlavní Crow HTTP server
    ├── 📄 logger.hpp                ← 📝 Logování pro C++
    ├── 📄 http_client.hpp           ← 🌐 HTTP klient (volá Python agent)
    │
    ├── 📄 tests.cpp                 ← 🧪 Testy (nejsou v Dockeru)
    │
    └── 📄 README.md                 ← Dokumentace C++ klienta
```

---

### 🎯 Jak spolu soubory komunikují?

```
┌─────────────────────────────────────────────────────────────┐
│                    🌐 UŽIVATEL (TY!)                         │
│              http://localhost:8000/train                     │
│              http://localhost:3000/train                     │
│              http://localhost:8080/train                     │
└──────────────────┬──────────────┬──────────────┬────────────┘
                   │              │              │
         ┌─────────▼────┐  ┌──────▼──────┐  ┌───▼────────┐
         │  🐍 PYTHON   │  │ 🟨 JAVASCRIPT│  │ ⚙️ C++     │
         │   Agent      │  │   Client     │  │  Client    │
         │  Port 8000   │  │  Port 3000   │  │ Port 8080  │
         └──────┬───────┘  └──────┬───────┘  └────┬───────┘
                │                 │                │
                │    ◄────────────┴────────────────┘
                │         HTTP requesty
                │
         ┌──────▼────────────────────────────────────┐
         │  🧠 AI MODEL (Random Forest)              │
         │                                            │
         │  📊 data_downloader.py                    │
         │      ↓                                     │
         │  ⚙️ feature_engineering.py                │
         │      ↓                                     │
         │  🎓 model_trainer.py                      │
         │      ↓                                     │
         │  💾 models/AAPL_model.pkl                 │
         │                                            │
         │  🔮 PREDIKCE                               │
         └───────────────────────────────────────────┘
```

---

### 📦 Co je v jednotlivých souborech?

#### 🐍 Python Agent (Mozek AI)

| Soubor | Co dělá | Proč je důležitý |
|--------|---------|------------------|
| `main.py` | REST API endpoints (`/train`, `/predict`, `/health`, `/plot`) | Vstupní brána - sem posíláš requesty |
| `agent.py` | Orchestrace (řídí celý proces) | Hlavní logika - rozhoduje co kdy zavolat |
| `data_downloader.py` | Stahuje data z Yahoo / generuje demo | Bez dat nemůže AI nic dělat |
| `feature_engineering.py` | Počítá MA(5,10,20), returns, volatility | Data přeměňuje na features pro AI |
| `model_trainer.py` | Trénuje Random Forest | Tady se AI učí předpovídat |
| `logger_config.py` | Nastavuje logy | Díky tomu vidíš co se děje |

#### 🟨 JavaScript Client

| Soubor | Co dělá | Proč je důležitý |
|--------|---------|------------------|
| `index.js` | Express.js server přeposílá requesty | Alternativa k přímému volání Python agenta |
| `logger.js` | Logování pro debugging | Vidíš průběh requestů |
| `package.json` | Definuje závislosti (Express, Axios) | Bez toho by Node.js nevěděl co nainstalovat |

#### ⚙️ C++ Client

| Soubor | Co dělá | Proč je důležitý |
|--------|---------|------------------|
| `main.cpp` | Crow HTTP server | Velmi rychlý server v C++ |
| `logger.hpp` | Logování (header-only) | Debug info pro C++ |
| `http_client.hpp` | HTTP klient přes libcurl | Volá Python agent |
| `CMakeLists.txt` | Build konfigurace | Říká jak zkompilovat program |

---

### 🔄 Životní cyklus requestu

**Příklad: Uživatel chce natrénovat model pro AAPL**

```
1️⃣ UŽIVATEL
   ↓
   POST http://localhost:8080/train
   Body: {"ticker":"AAPL", "horizon_days":5}

2️⃣ C++ CLIENT (main.cpp)
   ↓
   • Přijme request na Crow serveru
   • Zaloguje: "Train request received"
   • Použije http_client.hpp
   ↓
   Přepošle na: http://python-agent:8000/train

3️⃣ PYTHON AGENT (main.py)
   ↓
   • FastAPI endpoint /train
   • Validuje input (Pydantic)
   • Zavolá: agent.train()
   ↓
4️⃣ AGENT (agent.py)
   ↓
   • Zavolá: download_stock_data("AAPL")
   ↓
5️⃣ DATA DOWNLOADER (data_downloader.py)
   ↓
   • Zkusí stáhnout z Yahoo Finance
   • Pokud selže → generuje demo data
   • Vrátí DataFrame
   ↓
6️⃣ FEATURE ENGINEERING (feature_engineering.py)
   ↓
   • Spočítá: MA(5), MA(10), MA(20)
   • Spočítá: returns, volatility
   • Vytvoří target (cena za 5 dní)
   ↓
7️⃣ MODEL TRAINER (model_trainer.py)
   ↓
   • Vytvoří RandomForestRegressor
   • Natrénuje na datech
   • Uloží do: models/AAPL_5_model.pkl
   ↓
8️⃣ ODPOVĚĎ
   ↓
   {"status":"trained", "ticker":"AAPL", "n_training_samples":564}
   ↓
9️⃣ UŽIVATEL
   🎉 Model je natrénovaný!
```

---

### 🐳 Docker kontejnery

Každá služba běží ve svém "kontejneru" (krabičce):

```
┌─────────────────────────────────────────────────┐
│  🖥️  TVŮJ POČÍTAČ (HOST)                        │
│                                                  │
│  ┌────────────────────────────────────────────┐ │
│  │  🐳 DOCKER ENGINE                          │ │
│  │                                             │ │
│  │  ┌──────────────────────────────────────┐  │ │
│  │  │  📦 stock-prediction-python          │  │ │
│  │  │  • Ubuntu 22.04 base                 │  │ │
│  │  │  • Python 3.11                       │  │ │
│  │  │  • scikit-learn, pandas, plotly     │  │ │
│  │  │  • Port 8000 → localhost:8000       │  │ │
│  │  └──────────────────────────────────────┘  │ │
│  │                                             │ │
│  │  ┌──────────────────────────────────────┐  │ │
│  │  │  📦 stock-prediction-js              │  │ │
│  │  │  • Node.js 18 slim                   │  │ │
│  │  │  • Express.js, Axios                 │  │ │
│  │  │  • Port 3000 → localhost:3000       │  │ │
│  │  └──────────────────────────────────────┘  │ │
│  │                                             │ │
│  │  ┌──────────────────────────────────────┐  │ │
│  │  │  📦 stock-prediction-cpp             │  │ │
│  │  │  • Ubuntu 22.04 base                 │  │ │
│  │  │  • g++, CMake, Boost, libcurl       │  │ │
│  │  │  • Crow framework                    │  │ │
│  │  │  • Port 8080 → localhost:8080       │  │ │
│  │  └──────────────────────────────────────┘  │ │
│  │                                             │ │
│  │  🌐 stock-network (Docker bridge)          │ │
│  │     • python-agent:8000                    │ │
│  │     • js-client:3000                       │ │
│  │     • cpp-client:8080                      │ │
│  └─────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────┘
```

**Proč Docker?**
- ✅ Nemusíš instalovat Python, Node.js, C++ nástroje
- ✅ Funguje stejně na každém počítači
- ✅ Izolované prostředí (nezničí ti systém)
- ✅ Jednoduché spuštění: `docker-compose up -d`

---

### 📊 Datový tok

**Kde se berou data a kam jdou?**

```
1. YAHOO FINANCE (internet)
   ↓ (yfinance knihovna)
   NEBO
   📝 GENERÁTOR DEMO DAT
   ↓
2. RAW DATA (pandas DataFrame)
   Date | Open | High | Low | Close | Volume
   ↓
3. FEATURE ENGINEERING
   Přidá sloupce: ma_5, ma_10, ma_20, returns, volatility
   ↓
4. X (features) + y (target)
   X = [ma_5, ma_10, ma_20, returns, volatility]
   y = [Close za 5 dní]
   ↓
5. RANDOM FOREST TRAINING
   100 rozhodovacích stromů
   ↓
6. NATRÉNOVANÝ MODEL
   💾 models/AAPL_5_model.pkl (soubor ~10 KB)
   ↓
7. PREDIKCE
   Input: nové features
   Output: predicted_price
```

---

## 🛠️ Krok 1: Nainstaluj Docker Desktop

### Co je Docker?
Docker je jako "krabička", ve které běží tvoje aplikace. Díky tomu nemusíš instalovat Python, Node.js ani C++ - všechno je už uvnitř!

### Jak nainstalovat:

1. **Stáhni Docker Desktop:**
   - Jdi na: https://www.docker.com/products/docker-desktop
   - Klikni na **"Download for Windows"**
   - Počkej až se stáhne (může to trvat pár minut)

2. **Nainstaluj:**
   - Dvakrát klikni na stažený soubor
   - Klikej na "Next" a "Install"
   - Restartuj počítač když tě to vyzve

3. **Spusť Docker Desktop:**
   - Najdi Docker ikonu na ploše
   - Dvakrát klikni - otevře se okno s velrybou 🐋
   - Počkaj až uvidíš "Docker Desktop is running"

---

## 📁 Krok 2: Otevři složku s projektem

1. **Otevři PowerShell:**
   - Stiskni klávesu **Windows** + **R**
   - Napiš: `powershell`
   - Stiskni **Enter**
   - Otevře se modré okno s bílým textem

2. **Přejdi do složky projektu:**
   ```powershell
   cd C:\ubuntu\cpp\aicpp01
   ```
   
   💡 **Tip:** Stiskni **Enter** po napsání příkazu!

---

## 🐳 Krok 3: Spusť aplikaci v Dockeru

### Co se teď stane?
Docker vytvoří 3 "krabičky" (kontejnery):
- 🐍 **Python Agent** - Mozek s AI modelem
- 🟨 **JavaScript Client** - Prostředník (port 3000)
- ⚙️ **C++ Client** - Rychlý prostředník (port 8080)

### Příkaz ke spuštění:

```powershell
docker-compose up -d
```

### Co znamená `-d`?
Znamená "běž na pozadí" - nebudeš muset koukat na scrollující text!

### Čekání (2-5 minut poprvé):
```
[+] Building...      ← Docker staví krabičky
[+] Running 3/3      ← Všechny 3 krabičky běží!
✔ Container stock-prediction-python
✔ Container stock-prediction-js
✔ Container stock-prediction-cpp
```

---

## ✅ Krok 4: Ověř že to funguje

### Zkontroluj zdraví služeb:

Otevři prohlížeč (Chrome, Edge, Firefox...) a jdi na:

1. **Python Agent (AI mozek):**
   ```
   http://localhost:8000/health
   ```
   ✅ Měl bys vidět: `{"status":"ok"...}`

2. **JavaScript Client:**
   ```
   http://localhost:3000/health
   ```
   ✅ Měl bys vidět: `{"status":"ok"...}`

3. **C++ Client:**
   ```
   http://localhost:8080/health
   ```
   ✅ Měl bys vidět: `{"status":"ok"...}`

---

## 🎮 Krok 5: Hraj si s aplikací!

### 🏋️ Natrénuj AI model

Otevři PowerShell a napiš:

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/train" -Method Post -ContentType "application/json" -Body '{"ticker":"AAPL","horizon_days":5}'
```

**Co se děje?**
- AI se učí předpovídat cenu akcií Apple (AAPL)
- Používá 2 roky historických dat (nebo demo data)
- Učí se na 5 dní dopředu

**Výsledek:**
```
status             : trained
ticker             : AAPL
n_training_samples : 564
```
🎉 **Model je natrénovaný!**

---

### 🔮 Udělej predikci

```powershell
Invoke-RestMethod -Uri "http://localhost:8000/predict" -Method Post -ContentType "application/json" -Body '{"ticker":"AAPL","features":{"ma_5":150.5,"ma_10":149.2,"ma_20":148.8,"returns":0.02,"volatility":0.015}}'
```

**Co znamenají ta čísla?**
- `ma_5`: Průměrná cena za posledních 5 dní
- `ma_10`: Průměrná cena za posledních 10 dní  
- `ma_20`: Průměrná cena za posledních 20 dní
- `returns`: Kolik procent akcie vyrostla/klesla
- `volatility`: Jak moc se cena "hýbe" (čím víc, tím nebezpečnější)

**Výsledek:**
```
predicted_price : 106.80
```
💰 **AI myslí, že akcie bude stát $106.80!**

---

### 📊 Zobraz graf

Otevři v prohlížeči:
```
http://localhost:8000/plot/AAPL?days=60
```

**Co uvidíš:**
- 📈 **Zelené/červené svíčky** = historické ceny
- 🔴 **Červené diamanty** = predikce AI
- 📊 **Sloupcový graf** = kolik akcií se obchodovalo
- 🎯 **MAE/MAPE** = jak přesná je AI (čím míň, tím líp)

**Interaktivní funkce:**
- 🖱️ Pohyb myši = ukazuje přesné hodnoty
- 🔍 Táhni myší = přiblíž zajímavou část
- 🔄 Double-klik = reset zoom

---

## 🎯 Zkus jiné akcie!

### Microsoft (MSFT):
```powershell
# Natrénuj
Invoke-RestMethod -Uri "http://localhost:8000/train" -Method Post -ContentType "application/json" -Body '{"ticker":"MSFT","horizon_days":3}'

# Zobraz graf
Start-Process "http://localhost:8000/plot/MSFT?days=90"
```

### Google (GOOGL):
```powershell
Invoke-RestMethod -Uri "http://localhost:8000/train" -Method Post -ContentType "application/json" -Body '{"ticker":"GOOGL","horizon_days":7}'
```

---

## 🛑 Krok 6: Vypni aplikaci

Když skončíš hraní:

```powershell
docker-compose down
```

**Co se stane:**
- ⏹️ Všechny 3 kontejnery se vypnou
- 💾 Natrénované modely zůstanou uložené
- 🔄 Příště spustíš stejným příkazem: `docker-compose up -d`

---

## 🎓 Co ses naučil?

1. ✅ **Spustit Docker aplikaci**
2. ✅ **Pracovat s REST API**
3. ✅ **Trénovat Machine Learning model**
4. ✅ **Dělat predikce pomocí AI**
5. ✅ **Číst interaktivní grafy**
6. ✅ **Používat PowerShell příkazy**

---

## ⚠️ DŮLEŽITÉ VAROVÁNÍ!

### Tato aplikace JE JENOM NA UČENÍ! 🎓

**❌ NIKDY nepoužívej tyto predikce pro:**
- Nakupování skutečných akcií
- Investování peněz
- Finanční rozhodnutí

**✅ Používej JEN pro:**
- Učení jak funguje AI
- Zábavu s grafy
- Pochopení Machine Learning
- Experimentování s daty

**Proč není přesná?**
- Používá syntetická (falešná) data
- Má jenom 5 features (měla by jich mít stovky)
- Ignoruje novinky, ekonomiku, fundamenty
- Je to demo projekt, ne profesionální nástroj!

---

## 🐛 Co když něco nefunguje?

### 1. Docker neběží:
```
Error: Cannot connect to Docker daemon
```
**Řešení:** Spusť Docker Desktop a počkej až začne běžet

### 2. Port už používá někdo jiný:
```
Error: port is already allocated
```
**Řešení:** 
```powershell
docker-compose down
docker-compose up -d
```

### 3. Služba neodpovídá:
```
Error: Connection refused
```
**Řešení:** Počkej 30 sekund - služby se ještě startují

### 4. Graf se nezobrazuje:
**Řešení:** 
- Stiskni **F5** (refresh stránku)
- Zkus jiný prohlížeč (Chrome, Firefox)
- Zkontroluj že služba běží: `http://localhost:8000/health`

---

## 🎉 Gratulujeme!

Právě jsi spustil svou první AI aplikaci s:
- 🐍 Python Machine Learning
- 🟨 JavaScript API
- ⚙️ C++ vysokovýkonným serverem
- 🐳 Docker kontejnerizací
- 📊 Interaktivní vizualizací

**Jsi hvězda!** ⭐

---

## 📚 Co dál?

Chceš se naučit víc? Podívej se do těchto souborů:

- `README.md` - Technický popis projektu
- `python_agent/README.md` - Jak funguje AI agent
- `js_client/README.md` - JavaScript klient
- `cpp_client/README.md` - C++ klient

---

## 💬 Potřebuješ pomoc?

Zeptej se dospělého, který ti s tím pomohl! 👨‍👩‍👧‍👦

---

**Vytvořeno s ❤️ pro začátečníky a zvídavé děti!**
