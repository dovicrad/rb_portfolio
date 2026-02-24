# Potrofilo bankovních aplikací

## Jak spustit:
Šlo by pustit i lokálně, ale doufám že docker nebude problém, ale usnadnění práce :D

### Docker container
1. Stahnout si repozitář 
2. Zapnout si Docker Engine
3. Otevřít cmd v kořenové složce
4. Nastavit svůj OpenAI API klíč (OPENAI_API_KEY) jako proměnnou prostředí:
   - **Windows (CMD):** `set OPENAI_API_KEY=sk-...`
   - **Linux/macOS:** `export OPENAI_API_KEY='sk-...'`
5. Spustit aplikaci pomocí:
```bash
docker-compose up --build
```
6. Po spuštění kontejnerů otevřít na adrese http://127.0.0.1:8000


# Routes
- `/` → redirect to `/dashboard`
- `/dashboard` → dashboard with application graphs  
- `/aplikace` → list of applications (filtering, search)  
- `/aplikace/{id}` → application detail + Mermaid diagram  
- `/integrations` → RESTful API (CRUD for integrations)

## Class diagram
Diagram tříd je napsany v plantUml v souboru: ./class.puml