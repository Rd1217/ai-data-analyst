import os
import psycopg
from psycopg.rows import dict_row
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from openai import OpenAI
import sqlglot
from sqlglot import exp

app=FastAPI(title="AI Data Analyst")

def validate(sql):
    statements=sqlglot.parse(sql,read="postgres")
    if len(statements)!=1 or not isinstance(statements[0],exp.Select):
        raise ValueError("Only one SELECT is allowed")
    tree=statements[0]
    if any(isinstance(n,(exp.DDL,exp.DML,exp.Command,exp.Into,exp.Lock)) for n in tree.walk()):
        raise ValueError("Unsafe statement")
    if any(t.name!="sales" or t.db or t.catalog for t in tree.find_all(exp.Table)):
        raise ValueError("Only sales table is allowed")
    allowed={"SUM","AVG","COUNT","MIN","MAX","ROUND","COALESCE"}
    if any(f.sql_name().upper() not in allowed for f in tree.find_all(exp.Func)):
        raise ValueError("Function not allowed")
    return tree.sql(dialect="postgres")

class Query(BaseModel):
    question: str = Field(min_length=1,max_length=1000)

@app.post("/query")
def query(q: Query):
    if os.getenv("OPENAI_API_KEY"):
        sql=OpenAI().chat.completions.create(model=os.getenv("OPENAI_MODEL","gpt-4o-mini"),messages=[{"role":"system","content":"Return only PostgreSQL SELECT SQL, no markdown. Schema: sales(region text, amount numeric). Allowed functions SUM AVG COUNT MIN MAX ROUND COALESCE."},{"role":"user","content":q.question}]).choices[0].message.content
    else:
        sql="SELECT region, SUM(amount) AS total FROM sales GROUP BY region" if "region" in q.question.lower() else "SELECT SUM(amount) AS total FROM sales"
    try:
        sql=validate(sql)
    except (ValueError,sqlglot.errors.ParseError) as e:
        raise HTTPException(400,str(e))
    with psycopg.connect(os.environ["DATABASE_URL"],row_factory=dict_row) as conn:
        conn.execute("SET TRANSACTION READ ONLY")
        conn.execute("SET LOCAL statement_timeout = '3s'")
        rows=conn.execute("SELECT * FROM ("+sql+") AS result LIMIT 100").fetchall()
    return {"sql":sql,"rows":rows}
