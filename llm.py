import os
from langchain_groq import ChatGroq
from rag_db import get_response_string
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from templates import gen_pormpt_template, judge_prompt_template
from key import groq_key

os.environ["GROQ_API_KEY"] = groq_key
def llm_judgement(query, context, response):
    llm_judge = ChatGroq(
        temperature=0, 
        model_name="llama-3.3-70b-versatile",
    )
    judge_prompt = PromptTemplate.from_template(judge_prompt_template)
    judge_chain = judge_prompt | llm_judge | StrOutputParser()
    
    evaluation = judge_chain.invoke({
        "question": query,
        "context": context,
        "answer": response
    })
    return evaluation

def generate_response(query, db, res_count=3, judgement=False):
    
    llm = ChatGroq(
        temperature=0.2, 
        model_name="llama-3.1-8b-instant"
    )
    
    prompt = PromptTemplate.from_template(gen_pormpt_template)
    chain = prompt | llm | StrOutputParser()
        
    context = get_response_string(db, query, res_count=res_count)
    
    response = chain.invoke({
            "question": query,
            "context": context
    })
    if(judgement==True):
        evaluation = llm_judgement(query, context, response)
        response += '\n\n' + '--'*20 + '\n\n' + 'Judgement:' + evaluation
    return response