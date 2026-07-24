from database_movie import engine, Sessionlocal
from models_movie import Movies
from models_movie import Base
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, Field
from typing import Annotated,Literal,Optional
from fastapi.responses import JSONResponse

from sqlalchemy import asc, desc

Base.metadata.create_all(bind = engine)


app = FastAPI()

class movies_request(BaseModel):
    title : str 
    director : str
    genre : Literal["action", "comedy", "drama", "thriller"]
    duration : int 
    rating : float = Field(gt=0, le=5)


class movies_update(BaseModel):
    title : Optional[str] = Field(default=None)
    director : Optional[str] = Field(default=None)
    genre : Optional[Literal["action", "comedy", "drama", "thriller"]] = Field(default=None)
    duration : Optional[int] = Field(default=None)
    rating : Optional[float] = Field(default=None,gt=0, le=5) 


def get_db():
    db = Sessionlocal()
    try:
        yield db
    finally:
        db.close()

db_dependency = Annotated[Session, Depends(get_db)]
@app.get('/')
def see_movies(db : db_dependency):
    return db.query(Movies).all()

@app.get('/movie/{movie_id}')
def read_specific_movies(db : db_dependency, movie_id : int):
    specific_movie = db.query(Movies).filter(Movies.movie_id == movie_id).first()
    if specific_movie is not None:
        return specific_movie
    else:
        raise HTTPException(status_code=404, detail="Movies Not Found")

@app.post('/create')
def create_movies(db : db_dependency, new_movie: movies_request):
    movie_model = Movies(**new_movie.model_dump())
    db.add(movie_model)
    db.commit()
    db.refresh(movie_model)

    return JSONResponse(status_code= 201, content={'message': 'Movie created successfully'})

@app.put('/update/{movie_id}')
def Update_movie(db : db_dependency, movie_id : int, Update_movie : movies_update):
    movie = db.query(Movies).filter(Movies.movie_id == movie_id).first()
    if movie is None:
        raise HTTPException(status_code=404, detail='Movie not found')
    update_data = Update_movie.model_dump(exclude_unset= True,exclude_none=True)
    for key, value in update_data.items():
        setattr(movie, key , value)
    db.commit()
    db.refresh(movie)
    return JSONResponse(status_code=200, content={'message': 'movie updated successfully'})


@app.delete('/delete/{movie_id}')
def delete_movie(db : db_dependency, movie_id : int):
    movie = db.query(Movies).filter(Movies.movie_id == movie_id).first()
    if movie is None:
        raise HTTPException(status_code=404, detail='Movie not found')
    db.query(Movies).filter(Movies.movie_id == movie_id).delete()
    db.commit()
    return JSONResponse(status_code=200, content={'message': 'movie deleted successfully'})



@app.get("/movies/sort")
def sort_movies(
    db: db_dependency,
    sort_by: Literal["duration", "rating"] = "rating",
    order: Literal["asc", "desc"] = "desc"
):
    query = db.query(Movies)

    if sort_by == "duration":
        column = Movies.duration
    else:
        column = Movies.rating

    if order == "asc":
        query = query.order_by(asc(column))
    else:
        query = query.order_by(desc(column))

    return query.all()