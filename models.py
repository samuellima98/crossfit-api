from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, DateTime, ForeignKey, func
from datetime import datetime
from typing import List
from database import Base

class CentroTreinamento(Base):
    __tablename__ = "centros_treinamento"
    
    pk: Mapped[int] = mapped_column(Integer, primary_key=True)
    nome: Mapped[str] = mapped_column(String(20), unique=True)
    endereco: Mapped[str] = mapped_column(String(60))
    proprietario: Mapped[str] = mapped_column(String(30))
    
    atletas: Mapped[List["Atleta"]] = relationship(back_populates="centro_treinamento")

class Categoria(Base):
    __tablename__ = "categorias"
    
    pk: Mapped[int] = mapped_column(Integer, primary_key=True)
    nome: Mapped[str] = mapped_column(String(10), unique=True)
    
    atletas: Mapped[List["Atleta"]] = relationship(back_populates="categoria")

class Modalidade(Base):
    __tablename__ = "modalidades"
    
    pk: Mapped[int] = mapped_column(Integer, primary_key=True)
    nome: Mapped[str] = mapped_column(String(15), unique=True)

class Atleta(Base):
    __tablename__ = "atletas"
    
    pk: Mapped[int] = mapped_column(Integer, primary_key=True)
    nome: Mapped[str] = mapped_column(String(50))
    cpf: Mapped[str] = mapped_column(String(11), unique=True)
    idade: Mapped[int] = mapped_column(Integer)
    peso: Mapped[float] = mapped_column()
    sexo: Mapped[str] = mapped_column(String(1))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=func.now())
    
    centro_treinamento_pk: Mapped[int] = mapped_column(ForeignKey("centros_treinamento.pk"))
    categoria_pk: Mapped[int] = mapped_column(ForeignKey("categorias.pk"))
    
    centro_treinamento: Mapped["CentroTreinamento"] = relationship(back_populates="atletas")
    categoria: Mapped["Categoria"] = relationship(back_populates="atletas")