<<<<<<< HEAD
# AgroEduca - Protótipo com Clima e Upload

Este protótipo adiciona integração com OpenWeatherMap e upload de mídia para tutoriais.

## Chave de API (OpenWeatherMap)
1. Crie uma conta em https://openweathermap.org/ e gere uma chave API.
2. Exporte para a variável de ambiente:
   ```bash
   export OPENWEATHER_API_KEY='sua_chave_aqui'  # Linux/Mac
   setx OPENWEATHER_API_KEY "sua_chave_aqui"   # Windows (PowerShell)
   ```

## Como executar
1. Descompacte o ZIP
2. Crie e ative um ambiente virtual
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\\Scripts\\activate  # Windows
   ```
3. Instale dependências
   ```bash
   pip install -r requirements.txt
   ```
4. Rode a aplicação
   ```bash
   python app.py
   ```
5. Acesse http://127.0.0.1:5000
6. Inicialize o banco: http://127.0.0.1:5000/init-db

## Upload de tutoriais
- Faça login, acesse 'Enviar novo tutorial' e envie um arquivo (imagem, áudio ou vídeo) com título e descrição.
- Os arquivos serão armazenados em static/uploads.

## Observações de segurança
- Proteja a rota /init-db em produção.
- Valide tipos de arquivo mais estritamente se publicar em produção.
- Para produção, utilize um servidor WSGI (gunicorn) e banco mais robusto.
=======
# AgroEduca
>>>>>>> d7e86ec6962e83968a0831be87de745464ee9b0c
