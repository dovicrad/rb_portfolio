# Potrofilo bankovních aplikací

## Jak spustit:
1. Zkopírovat `.env.example` jako `.env`
2. Do `.env` vložit svůj OpenAI API klíč (OPENAI_API_KEY)
3. Spustit aplikaci pomocí:
   docker-compose up --build
4. Po spuštění kontejnerů otevřít:
   http://127.0.0.1:8000

## link tree
- **/** redirect na dashboard
- **/dashboard** dashboard s grafy o aplikacich
- **/aplikace** seznam aplikaci s filtrovanim
- **/aplikace/{id}** detail aplikace, kde se bude generovat mermaid

## diagram
diagram je napsany v plantUml v souboru: ./class.puml