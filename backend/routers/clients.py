from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from models.db import Client, get_db
from models.schemas import ClientCreate, ClientResponse

router = APIRouter(prefix="/api/clients", tags=["clients"])


@router.get("/", response_model=list[ClientResponse])
def list_clients(db: Session = Depends(get_db)):
    return db.query(Client).all()


@router.get("/{client_id}", response_model=ClientResponse)
def get_client(client_id: int, db: Session = Depends(get_db)):
    client = db.query(Client).filter(Client.id == client_id).first()
    if not client:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return client


@router.post("/", response_model=ClientResponse)
def create_client(data: ClientCreate, db: Session = Depends(get_db)):
    client = Client(name=data.name, dni=data.dni, folder_path=data.folder_path)
    db.add(client)
    db.commit()
    db.refresh(client)
    return client
