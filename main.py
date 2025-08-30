# main.py
from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import List, Optional
import asyncio
from datetime import datetime


from database import get_db, engine
from models import Base, Atleta, CentroTreinamento, Categoria, Modalidade
from schemas import (
    AtletaCreate, Atleta as AtletaSchema,
    CentroTreinamentoCreate, CentroTreinamento as CentroSchema,
    CategoriaCreate, Categoria as CategoriaSchema,
    ModalidadeCreate, Modalidade as ModalidadeSchema
)


app = FastAPI(
    title="CrossFit Competition API",
    description="API para gerenciamento de competições de CrossFit",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.on_event("startup")
async def create_tables():
    """Criar tabelas no banco"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)



@app.post("/centros-treinamento/", response_model=CentroSchema, status_code=201)
async def criar_centro_treinamento(
    centro: CentroTreinamentoCreate,
    db: AsyncSession = Depends(get_db)
):
    """Criar novo centro de treinamento"""
    db_centro = CentroTreinamento(**centro.model_dump())
    db.add(db_centro)
    
    try:
        await db.commit()
        await db.refresh(db_centro)
        return db_centro
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Nome do centro já existe")

@app.get("/centros-treinamento/", response_model=List[CentroSchema])
async def listar_centros_treinamento(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """Listar centros de treinamento"""
    result = await db.execute(
        select(CentroTreinamento).offset(skip).limit(limit)
    )
    return result.scalars().all()

@app.get("/centros-treinamento/{centro_pk}", response_model=CentroSchema)
async def obter_centro_treinamento(
    centro_pk: int,
    db: AsyncSession = Depends(get_db)
):
    """Obter centro específico"""
    result = await db.execute(
        select(CentroTreinamento).where(CentroTreinamento.pk == centro_pk)
    )
    centro = result.scalar_one_or_none()
    
    if not centro:
        raise HTTPException(status_code=404, detail="Centro não encontrado")
    
    return centro

@app.delete("/centros-treinamento/{centro_pk}", status_code=204)
async def deletar_centro_treinamento(
    centro_pk: int,
    db: AsyncSession = Depends(get_db)
):
    """Deletar centro"""
    result = await db.execute(
        select(CentroTreinamento).where(CentroTreinamento.pk == centro_pk)
    )
    centro = result.scalar_one_or_none()
    
    if not centro:
        raise HTTPException(status_code=404, detail="Centro não encontrado")
    
    await db.delete(centro)
    await db.commit()



@app.post("/categorias/", response_model=CategoriaSchema, status_code=201)
async def criar_categoria(
    categoria: CategoriaCreate,
    db: AsyncSession = Depends(get_db)
):
    """Criar nova categoria"""
    db_categoria = Categoria(**categoria.model_dump())
    db.add(db_categoria)
    
    try:
        await db.commit()
        await db.refresh(db_categoria)
        return db_categoria
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Nome da categoria já existe")

@app.get("/categorias/", response_model=List[CategoriaSchema])
async def listar_categorias(db: AsyncSession = Depends(get_db)):
    """Listar categorias"""
    result = await db.execute(select(Categoria))
    return result.scalars().all()

@app.get("/categorias/{categoria_pk}", response_model=CategoriaSchema)
async def obter_categoria(
    categoria_pk: int,
    db: AsyncSession = Depends(get_db)
):
    """Obter categoria específica"""
    result = await db.execute(
        select(Categoria).where(Categoria.pk == categoria_pk)
    )
    categoria = result.scalar_one_or_none()
    
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoria não encontrada")
    
    return categoria



@app.post("/modalidades/", response_model=ModalidadeSchema, status_code=201)
async def criar_modalidade(
    modalidade: ModalidadeCreate,
    db: AsyncSession = Depends(get_db)
):
    """Criar nova modalidade"""
    db_modalidade = Modalidade(**modalidade.model_dump())
    db.add(db_modalidade)
    
    try:
        await db.commit()
        await db.refresh(db_modalidade)
        return db_modalidade
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=400, detail="Nome da modalidade já existe")

@app.get("/modalidades/", response_model=List[ModalidadeSchema])
async def listar_modalidades(db: AsyncSession = Depends(get_db)):
    """Listar modalidades"""
    result = await db.execute(select(Modalidade))
    return result.scalars().all()



@app.post("/atletas/", response_model=AtletaSchema, status_code=201)
async def criar_atleta(
    atleta: AtletaCreate,
    db: AsyncSession = Depends(get_db)
):
    """Criar novo atleta"""
    # Verificar se centro e categoria existem
    centro_result = await db.execute(
        select(CentroTreinamento).where(CentroTreinamento.pk == atleta.centro_treinamento_pk)
    )
    if not centro_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Centro de treinamento não encontrado")
    
    categoria_result = await db.execute(
        select(Categoria).where(Categoria.pk == atleta.categoria_pk)
    )
    if not categoria_result.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Categoria não encontrada")
    
    db_atleta = Atleta(**atleta.model_dump())
    db.add(db_atleta)
    
    try:
        await db.commit()
        await db.refresh(db_atleta, ["centro_treinamento", "categoria"])
        return db_atleta
    except Exception:
        await db.rollback()
        raise HTTPException(status_code=400, detail="CPF já cadastrado")

@app.get("/atletas/", response_model=List[AtletaSchema])
async def listar_atletas(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    nome: Optional[str] = Query(None, description="Filtrar por nome"),
    categoria_pk: Optional[int] = Query(None, description="Filtrar por categoria"),
    centro_pk: Optional[int] = Query(None, description="Filtrar por centro"),
    db: AsyncSession = Depends(get_db)
):
    """Listar atletas com filtros"""
    query = select(Atleta).options(
        selectinload(Atleta.centro_treinamento),
        selectinload(Atleta.categoria)
    )
    
    # Aplicar filtros
    if nome:
        query = query.where(Atleta.nome.ilike(f"%{nome}%"))
    if categoria_pk:
        query = query.where(Atleta.categoria_pk == categoria_pk)
    if centro_pk:
        query = query.where(Atleta.centro_treinamento_pk == centro_pk)
    
    # Paginação
    query = query.offset(skip).limit(limit)
    
    result = await db.execute(query)
    return result.scalars().all()

@app.get("/atletas/{atleta_pk}", response_model=AtletaSchema)
async def obter_atleta(
    atleta_pk: int,
    db: AsyncSession = Depends(get_db)
):
    """Obter atleta específico"""
    result = await db.execute(
        select(Atleta)
        .options(
            selectinload(Atleta.centro_treinamento),
            selectinload(Atleta.categoria)
        )
        .where(Atleta.pk == atleta_pk)
    )
    atleta = result.scalar_one_or_none()
    
    if not atleta:
        raise HTTPException(status_code=404, detail="Atleta não encontrado")
    
    return atleta

@app.delete("/atletas/{atleta_pk}", status_code=204)
async def deletar_atleta(
    atleta_pk: int,
    db: AsyncSession = Depends(get_db)
):
    """Deletar atleta"""
    result = await db.execute(
        select(Atleta).where(Atleta.pk == atleta_pk)
    )
    atleta = result.scalar_one_or_none()
    
    if not atleta:
        raise HTTPException(status_code=404, detail="Atleta não encontrado")
    
    await db.delete(atleta)
    await db.commit()



@app.get("/estatisticas/geral")
async def obter_estatisticas_gerais(db: AsyncSession = Depends(get_db)):
    """Estatísticas gerais"""
    total_atletas_task = db.execute(select(func.count(Atleta.pk)))
    total_centros_task = db.execute(select(func.count(CentroTreinamento.pk)))
    total_categorias_task = db.execute(select(func.count(Categoria.pk)))
    total_modalidades_task = db.execute(select(func.count(Modalidade.pk)))
    
    results = await asyncio.gather(
        total_atletas_task,
        total_centros_task,
        total_categorias_task,
        total_modalidades_task
    )
    
    return {
        "total_atletas": results[0].scalar(),
        "total_centros_treinamento": results[1].scalar(),
        "total_categorias": results[2].scalar(),
        "total_modalidades": results[3].scalar()
    }

@app.get("/estatisticas/atletas-por-categoria")
async def obter_atletas_por_categoria(db: AsyncSession = Depends(get_db)):
    """Atletas por categoria"""
    result = await db.execute(
        select(Categoria.nome, func.count(Atleta.pk).label("total_atletas"))
        .join(Atleta, Categoria.pk == Atleta.categoria_pk, isouter=True)
        .group_by(Categoria.pk, Categoria.nome)
        .order_by(func.count(Atleta.pk).desc())
    )
    
    return [
        {"categoria": nome, "total_atletas": total}
        for nome, total in result.all()
    ]



@app.get("/health")
async def health_check():
    """Health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now(),
        "message": "API funcionando!"
    }

@app.get("/")
async def root():
    """Endpoint raiz"""
    return {
        "message": "CrossFit Competition API",
        "version": "1.0.0",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)