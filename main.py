from fastapi import FastAPI
import time
import uvicorn
import threading
import os
import signal

app = FastAPI()

# Variável global para rastrear a última requisição
last_request_time = time.time()

# Semáforo para sincronizar acesso à variável global
semaphore = threading.Semaphore(1)

def shutdown_server():
    """Função para encerrar o servidor."""
    print("Server is shutting down...")
    
    os.kill(os.getpid(), signal.SIGINT)

def check_inactivity():
    """Verifica inatividade e desliga o servidor após 5 segundos."""
    global last_request_time
    while True:
        current_time = time.time()
        # Aquisição do semáforo antes de acessar a variável global
        semaphore.acquire()
        if current_time - last_request_time > 5:
            shutdown_server()
        # Liberação do semáforo após o acesso
        semaphore.release()
        time.sleep(1)

@app.get("/")
def read_root():
    """Rota que atualiza o tempo da última requisição."""
    # Aquisição do semáforo antes de acessar a variável global
    global last_request_time
    semaphore.acquire()
    last_request_time = time.time()
    # Liberação do semáforo após o acesso
    semaphore.release()
    return {"message": "Hello, World!"}

if __name__ == "__main__":
    # Inicia a thread de verificação de inatividade
    shutdown_thread = threading.Thread(target=check_inactivity, daemon=True)
    shutdown_thread.start()
    
    # Inicia o servidor FastAPI com uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
