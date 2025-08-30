from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

# Centro de Treinamento
class CentroTreinamentoCreate(BaseModel):
    nome: str = Field(max_length=20)
    endereco: str = Field(max_length=60)
    proprietario: str = Field(max_length=30)

class CentroTreinamento(BaseModel):
    pk: int
    nome: str
    endereco: str
    proprietario: str

# Categoria
class CategoriaCreate(BaseModel):
    nome: str = Field(max_length=10)

class Categoria(BaseModel):
    pk: int
    nome: str

# Modalidade
class ModalidadeCreate(BaseModel):
    nome: str = Field(max_length=15)

class Modalidade(BaseModel):
    pk: int
    nome: str

# Atleta
class AtletaCreate(BaseModel):
    nome: str = Field(max_length=50)
    cpf: str = Field(min_length=11, max_length=11)
    idade: int = Field(ge=12, le=100)
    peso: float = Field(gt=0, le=300)
    sexo: str = Field(pattern="^[MF]$")
    centro_treinamento_pk: int
    categoria_pk: int

class Atleta(BaseModel):
    pk: int
    nome: str
    cpf: str
    idade: int
    peso: float
    sexo: str
    created_at: datetime
    centro_treinamento: CentroTreinamento
    categoria: Categoria