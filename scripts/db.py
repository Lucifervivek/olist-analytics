from sqlalchemy import create_engine

engine = create_engine("postgresql+psycopg2://analyst:analyst123@localhost/olist")
