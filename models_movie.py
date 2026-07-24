from database_movie import Base

from sqlalchemy import Column, Integer, String,Float,ForeignKey

class Movies(Base):
    __tablename__ = 'movie'

    movie_id = Column(Integer,primary_key=True, index=True)
    title = Column(String)
    director = Column(String)
    genre = Column(String)
    duration = Column(Integer)
    rating = Column(Float)
