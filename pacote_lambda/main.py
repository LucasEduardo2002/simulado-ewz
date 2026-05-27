import requests
import json
import boto3


PIPEFY_URL = "https://api.pipefy.com/graphql"
PIPEFY_TOKEN = "eyJhbGciOiJIUzUxMiJ9.eyJpc3MiOiJQaXBlZnkiLCJpYXQiOjE3Nzk3NTU2NzksImp0aSI6IjI2ODIxNDM4LTJkZWQtNDcyZS1iZDk5LTAxNjY2MWE1OTdhYSIsInN1YiI6MzA3ODgxNTM5LCJ1c2VyIjp7ImlkIjozMDc4ODE1MzksImVtYWlsIjoibHVjYXNlZHVhcmRvY24xMkBnbWFpbC5jb20ifSwidXNlcl90eXBlIjoiYXV0aGVudGljYXRlZCJ9.rTZ3CDdhJKvYKBQ-1QPBkSt-2MocWKP-sirqsfQ3HFwOAveQCz6DACHz3aZvb8V4gOEuhwRWMm_Y0J9OaGQ-Gg"
BUCKET_NAME = "ewz-simulado-tecnico-lucas"

s3_client = boto3.client('s3')

headers = {
    "Authorization": f"Bearer {PIPEFY_TOKEN}",
    "Content-Type": "application/json"
}

def lambda_handler(event, context):
    print("O Lambda foi disparado pelo API Gateway!")
    
    try:
        if 'body' in event:
            corpo_requisicao = json.loads(event['body'])
            card_id = corpo_requisicao.get('card_id')
        else:
            card_id = event.get('card_id', 1356334005)
            
        if not card_id:
            raise ValueError("O card_id não foi encontrado no payload.")
            
    except Exception as e:
        return {
            'statusCode': 400,
            'body': json.dumps(f"Erro ao processar parâmetros: {str(e)}")
        }

    query = f"""
        {{
        card(id: {card_id}) {{
        title
        current_phase {{
            name
        }}
        fields {{
            name
            value
        }}
        }}
        }}
    """
    
    payload = { "query": query }

    try:
        response = requests.post(PIPEFY_URL, json=payload,  headers=headers)

        if response.status_code == 200:
            dados = response.json()
            
            nome_arquivo = f"card_{card_id}.json"
            conteudo_arquivo = json.dumps(dados, ensure_ascii=False)
            
            s3_client.put_object(Bucket=BUCKET_NAME, Key=nome_arquivo, Body=conteudo_arquivo.encode('utf-8'))
            print(f"Arquivo {nome_arquivo} salvo no bucket {BUCKET_NAME}  com sucesso!")
            
            return{
                "statusCode": 200,
                "body": json.dumps({"Message": "Sucesso! dados recebidos:", "dados": dados}, ensure_ascii=False)
            }
        else:
            return{
                "statusCode": response.status_code,
                "body": json.dumps({"Message": "Erro na requisição"}, ensure_ascii=False)
            }
    except Exception as e:
        print(f"Erro ao fazer a requisição: {e}")
        
        
if __name__ == "__main__":
    
    evento_teste = {
        "card_id" : 1356334005
    }
    
    resultado = lambda_handler(evento_teste, None)
    
    print(json.dumps(resultado, indent=2, ensure_ascii=False))