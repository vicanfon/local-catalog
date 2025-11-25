# Validator Project


## Run in docker: 
```bash
# View logs from both containers
docker-compose up -d

```

## Run locally

### Backend 


```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development

```bash
cd frontend
npm install
npm run serve
```
UI accessible at localhost:8080
