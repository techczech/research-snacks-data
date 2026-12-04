import json,sys,urllib.request
A="https://xvonuqz0ik.execute-api.us-east-1.amazonaws.com/prod/search"
Q={"lab":["lab meeting recordings","laboratory meeting transcripts","video recordings laboratory work","laboratory ethnography","scientists at work video","electronic laboratory notebook","laboratory notebooks dataset","research group meeting audio","egocentric video laboratory","laboratory practice observation video","laboratory protocols knowledge base","scientific collaboration conversation transcripts","wet lab procedure video dataset","interviews with scientists transcripts"],
"patient":["patient interview transcripts","qualitative interviews patients transcripts","doctor patient consultation recordings","clinical consultation audio recordings","patient narratives interviews","focus group transcripts patients","medical conversation dataset","patient experience interview audio","caregiver interview transcripts","clinician interviews qualitative data"]}
out=[]
for grp,qs in Q.items():
  for q in qs:
    d=json.load(urllib.request.urlopen(urllib.request.Request(A,json.dumps({"query":q,"page":1,"size":25,"sort":"rel","filters":{}}).encode(),{"Content-Type":"application/json"})))
    print(grp,q,d['total_count'],file=sys.stderr)
    for r in d['results']:
      s=r['_source'];out.append(dict(grp=grp,q=q,id=r['_id'],title=s.get('title'),repo=s.get('repository_name'),year=(s.get('issued') or '')[:4],url=s.get('homepage'),desc=(s.get('description') or '')[:400].replace('\n',' '),kw=s.get('keywords')))
json.dump(out,open('hits.json','w'),ensure_ascii=False)
