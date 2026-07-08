from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy import String, DateTime, ForeignKey, Text, Enum, Boolean
from datetime import datetime, timezone, date
import sqlalchemy as sa
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

class Base(DeclarativeBase):
  pass

db = SQLAlchemy(model_class=Base)



class User(db.Model, UserMixin):
   __tablename__ = "users"

   user_id: Mapped[int] = mapped_column(primary_key= True)
   username: Mapped[str] = mapped_column(String(50), unique= True)
   email: Mapped[str] = mapped_column(String(128), unique= True)
   password_hash: Mapped[str] = mapped_column(String(255))
   created_at: Mapped[datetime] = mapped_column(DateTime(timezone= True), default=lambda: datetime.now(timezone.utc))

   watchlists: Mapped[list["Watchlist"]] = relationship(back_populates= "user", cascade= "all, delete-orphan" )
   user_media: Mapped[list["UserMedia"]] =  relationship(back_populates= "user")

   def get_id(self):
      return str(self.user_id)
   
   def set_password(self, password):
      self.password_hash = generate_password_hash(password)

   def check_password(self, password):
      return check_password_hash(self.password_hash, password)
   


class Watchlist(db.Model):
   __tablename__ = "watchlists"

   __table_args__ = (sa.UniqueConstraint("user_id", "watchlist_name"),)

   watchlist_id: Mapped[int] = mapped_column(primary_key= True)
   user: Mapped["User"] = relationship(back_populates="watchlists")
   user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"))
   watchlist_name : Mapped[str] = mapped_column(String(100))
   created_at: Mapped[datetime] = mapped_column(DateTime(timezone= True), default=lambda: datetime.now(timezone.utc))
   
   media_watchlist: Mapped[list["MediaWatchlist"]] = relationship(back_populates="watchlist", cascade="all, delete-orphan")
   


class Media(db.Model):
   __tablename__ = "media_info"

   media_id: Mapped[int] = mapped_column(primary_key= True)
   imdb_id: Mapped[str] = mapped_column(String(15), unique= True)
   title: Mapped[str] = mapped_column(String(50))
   poster_url: Mapped[str] = mapped_column(String(100))
   release_date: Mapped[str] = mapped_column(String(20))
   plot: Mapped[str] = mapped_column(Text)
   metascore: Mapped[str] = mapped_column(String(10))
   imdb_rating: Mapped[str] = mapped_column(String(10))
   type: Mapped[str] = mapped_column(Enum("movie", "series", name= "media_type"))

   media_watchlist: Mapped[list["MediaWatchlist"]] = relationship(back_populates="media")
   user_media: Mapped[list["UserMedia"]] =  relationship(back_populates= "media")
   genres: Mapped[list["Genre"]] = relationship(secondary= "media_genre", back_populates="medias")




class Genre(db.Model):
   __tablename__ = "genres"

   genre_id: Mapped[int] = mapped_column(primary_key= True)
   genre_name: Mapped[str] = mapped_column(String(20), unique= True)

   medias: Mapped[list["Media"]] = relationship(secondary= "media_genre", back_populates="genres")




class MediaWatchlist(db.Model): 
   __tablename__ = "media_watchlist"

   watchlist_id: Mapped[int] = mapped_column(ForeignKey("watchlists.watchlist_id"), primary_key= True)
   media_id: Mapped[int] = mapped_column(ForeignKey("media_info.media_id"), primary_key= True)
   date_added: Mapped[date] = mapped_column(default= date.today)

   watchlist: Mapped["Watchlist"] =  relationship(back_populates="media_watchlist")
   media: Mapped["Media"] = relationship(back_populates= "media_watchlist")




class UserMedia(db.Model):
   __tablename__ = "user_media"

   user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), primary_key= True)
   media_id: Mapped[int] = mapped_column(ForeignKey("media_info.media_id"), primary_key= True)
   have_watched: Mapped[bool] = mapped_column(Boolean, default= False)

   user: Mapped["User"] = relationship(back_populates="user_media")
   media: Mapped["Media"] = relationship(back_populates="user_media")




MediaGenre = sa.Table(
   "media_genre",
   Base.metadata,
   sa.Column("media_id", sa.ForeignKey("media_info.media_id"), primary_key= True),
   sa.Column("genre_id", sa.ForeignKey("genres.genre_id"), primary_key= True)
)

