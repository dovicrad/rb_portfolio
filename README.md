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

# Co bych změnil, bylo být více času..
- Security 
  - login/registr
  - omezení přístupu podle oprávnění
  - lepší handle s django_key
- Performance
  - Vektorovou db v dockeru
  - Zlepšit Ai
    - vyzkoušet více ai modelů (vzal jsem 4.1-mini na všechno a jiné jsem nezkoušel)
    - vyladit prompty
- UI/UX
  - Více relevantních statů v dashboardu, možná timeline v dashboard
  - Celkově zlepšit UX design
- Kód
  - Některé soubory rozkouskouvat do menších čitelnějších celků, stejně tak některé metody
  - Udělat unit a integrační testy
- Data
  - Zvetšit model dat
  - Pro mock data vytvořit více diverzity nebo skrze CI/CD a fetchovat reálná data :D 

# Routes
- `/` → redirect to `/dashboard`
- `/dashboard` → dashboard with application graphs  
- `/aplikace` → list of applications (filtering, search)  
- `/aplikace/{id}` → application detail + Mermaid diagram  
- `/integrations` → RESTful API (CRUD for integrations)

## Class diagram
Diagram tříd je napsany v plantUml v souboru: ./class.puml