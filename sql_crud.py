from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import sessionmaker, declarative_base, Session
from fastapi import FastAPI, Depends, HTTPException, status

app = FastAPI()

DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread":False}
)
sessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

class Todo(Base):
    __tablename__ = "todos"
    id = Column(Integer, primary_key=True)
    title = Column(String)
    completed = Column(String)

Base.metadata.create_all(bind=engine)

def get_db():
    db = sessionLocal()
    try:
        yield db
    finally:
        db.close()

# @app.get("/")
# def home(db:Session = Depends(get_db)):
#     return {
#         "message":"connected to db successfully"
#     }
@app.post("/create")
def create_data(title:str,db:Session=Depends(get_db)):
    todo = Todo(title=title, completed="False")
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return{
        "msg": "Here is the data",
        "Data":todo
    }
@app.get("/getdata")
def getdata(db:Session=Depends(get_db)):
    todo = db.query(Todo).all()
    return{
        "data":todo
    }
@app.get("/getdata/{id}")
def getiddata(id:int,db:Session=Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id==id).first()
    if not todo:
        raise HTTPException(status.HTTP_400_BAD_REQUEST)
    return{
        "data":todo
    }

@app.put("/putdata")
def putdata(id:int,title:str,db:Session=Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id==id).first()
    if not todo:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)
    todo.title = title
    todo.completed = "True"
    db.commit()
    db.refresh(todo)
    return{
        "msg":"Done with the update work",
        "data":todo
    }
@app.delete("/delete")
def delete(id:int, db:Session=Depends(get_db)):
    todo = db.query(Todo).filter(Todo.id==id).first()
    if not todo:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST)
    db.delete(todo)
    db.commit()
    return {
        "msg":f"Deleted the given id:{id} data"
    }
