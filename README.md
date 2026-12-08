# LAGUPPSTÄLLNING
Ett program för att hantera personallistor. 

100 % hobbyprojekt, 0 % vibekodat, dvs. ingen AI har haft tillgång till kodbasen och all kod har granskats 
och hanterats manuellt (på gott och ont). Däremot har Claude AI använts som en avancerad sökmotor för att bolla frågor
och snabbt hitta lösningar på problem.

## Bakgrund
Allt började med en frustration över röriga personallistor. En databas kändes som den självklara lösningen för att
hantera denna information. En databas är dock svår att läsa och hantera utan kompetens i SQL och jag ville inte att
systemet skulle vara beroende av mig. Någon form av ett grafiskt gränssnitt kändes därför som ett måste. Först tänkte 
jag mig en Access-databas men det förutsätter att den som ska läsa ur databasen har Microsoft Access. Jag provade med 
open source-varianten LibreOffice Base men jag gav snart upp på grund av alla buggar. Jag funderade också på någon 
Excel-variant men min bedömning var att det skulle krävas rätt avanserade frågor och säkert en del macron. Även det 
kändes opraktiskt och svårt att underhålla. 

I brist på andra idéer tänkte jag att det är lika bra att programmera ihop något själv. Då jag jobbar i Python och 
med databashantering dagligdags kändes det som den smidigaste lösningen. Min erfarenhet av att programmera grafiska 
gränssnitt och UX är dock begränsad men jag såg det som ett inlärningstillfälle.

### Mål
- Ett system för att hantera personallistor.

### Syfte
Förenkla personaladministrationen. Samt ett inlärningstillfälle att programmera GUI. 

### Krav
- Ingen dubbellagring av data med flera olika listor på olika platser som ibland säger samma sak ibland inte. 
- Byggt på programvara som är fritt tillgänglig eller som de flesta har.
- Säker hantering av personuppgifter.  
- Data ska kunna gå att läsas även utan denna programvara.  

## Så funkar det
Programmet är ett grafiskt gränssnitt (GUI), programmerat i Python. Programmet skapar och läser från en krypterad 
SQLite (filbaserad) databas som ligger på användarens dator. Användaren sätter ett lösenord på databasen, vilket gör att 
bara den som har lösenordet kan läsa ur databasen. Data ur databasen går att läsa direkt med open source-programvara,
t.ex. DB Browser (SQLCipher), men då är det lite svårhanterat.

Programmet Laguppställning läser och skriver till databasen och gör användningen lättare. 

### Installera
Enklast är att installera programmet direkt från installationsfilerna (finns för Windows och Mac). 
Det går även att bygga programmet själv eller köra Python-koden direkt. 

#### Från fil
Gå till [Releases](https://github.com/antpn/laguppstallning/releases) och ladda hem installationsfilen för den 
senaste versionen.
- Windows: 
  - Ladda hem filen som heter `Laguppstallning-<versionnummer>-setup.exe`
  - Du kan behöva godkänna att du vill köra filen när du dubbelklickar på den. 
- Mac: 
  - Ladda hem filen som heter `Laguppstallning-<versionsnummer>-mac.dmg`
  - Du kan behöva gå till "Systeminställningar" → "Integritet och säkerhet" och klicka på “Öppna ändå” 

#### Bygg programmet själv från källkoden
För att bygga programmet själv behöver du Python och gärna git. Vill du bygga en installationsfil på Windows behövs 
också programmet Inno Setup. 

**Windows**
```powershell
git clone https://github.com/antpn/laguppstallning.git   # Laddar hem projektet
cd laguppstallning
python -m venv .venv                                     # Skapar en python-miljö där paketen installeras i mappen
.venv\Scripts\python -m pip install -r requirements.txt  # Installerar python-paketen som behövs för projektet

.venv\Scripts\python build.py                            # Bygger program-filen, kör antingen detta eller nästa rad
.venv\Scripts\python build.py --installer                # Bygger även installationsprogrammet (kräver Inno Setup)
```

**Mac**
```bash
git clone https://github.com/antpn/laguppstallning.git  # Laddar hem projektet
cd laguppstallning
python3 -m venv .venv                                  # Skapar en python-miljö där paketen installeras i mappen
.venv/bin/python -m pip install -r requirements.txt    # Installerar python-paketen som behövs för projektet

.venv/bin/python build.py                              # Bygger program-filen, kör antingen detta eller nästa rad
.venv/bin/python build.py --installer                  # Bygger även en .dmg-fil
```

Allt hamnar i mappen `dist`:

| | Program | Installationsfil |
|---|---|---|
| Windows | `Laguppstallning/Laguppstallning.exe` | `Laguppstallning-<version>-setup.exe` |
| macOS | `Laguppstallning.app` | `Laguppstallning-<version>-mac.dmg` |

På Windows består programmet av hela mappen `Laguppstallning`, inte bara exe-filen.

#### Köra från källkoden

**Windows**
```powershell
git clone https://github.com/antpn/laguppstallning.git
cd laguppstallning
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt

.venv\Scripts\python main.py
```
**Mac**
```bash
git clone https://github.com/antpn/laguppstallning.git
cd laguppstallning
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt

.venv/bin/python main.py
```

