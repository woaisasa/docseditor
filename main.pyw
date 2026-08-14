import flask
import webview
import threading
import json
import os
import sys


app=flask.Flask("app")

bsd=os.path.dirname(os.path.realpath(sys.argv[0]))


@app.route("/edit")
def main():
    return open(bsd+"/index.html","rb").read()



@app.route("/load/article")
def loadarticle():
    name=flask.request.args.get("name")
    return flask.send_file(bsd+"/mydocs/"+name+"/index.json"),200




@app.route("/save/docs",methods=["GET","PUT"])
def docsread():
    if flask.request.method=="PUT":
        czb=False
        data=json.loads(flask.request.data.decode("utf-8"))
        try:
            open(bsd+"/mydocs/"+data["name"]+"/html/"+data["uuid"]+".html","r")
        except:
            czb=True
        
        thefile=open(bsd+"/mydocs/"+data["name"]+"/html/"+data["uuid"]+".html","w",encoding="utf-8")
        thefile.write(data["text"])
        thefile.close()
        indexjson=open(bsd+"/mydocs/"+data["name"]+"/index.json","r")
        indexjsondata=json.loads(indexjson.read())
        indexjson.close()
        if czb:
            indexjsondata["docs"].append({"uuid":data["uuid"],"name":"未命名"})
        indexjson=open(bsd+"/mydocs/"+data["name"]+"/index.json","w")
        indexjson.write(json.dumps(indexjsondata))
        indexjson.close()
        return json.dumps({"czb":czb})

    else:
        thefile=open(bsd+"/mydocs/"+flask.request.args.get("name")+"/html/"+flask.request.args.get("uuid")+".html","r",encoding="utf-8")
        data=thefile.read()
        thefile.close()
        send={}
        send["text"]=data
        return json.dumps(send)
@app.route("/save/editfile",methods=["PATCH","DELETE"])
def editfile():
    if flask.request.method=="PATCH":
        data=json.loads(flask.request.data.decode("utf-8"))
        indexjson=open(bsd+"/mydocs/"+data["name"]+"/index.json","r")
        indexjsondata=json.loads(indexjson.read())
        indexjson.close()
        indexjsondata["docs"][data["number"]]["name"]=data["editname"]
        indexjson=open(bsd+"/mydocs/"+data["name"]+"/index.json","w")
        indexjson.write(json.dumps(indexjsondata))
        indexjson.close()
        return indexjsondata
    if flask.request.method=="DELETE":
        data=json.loads(flask.request.data.decode("utf-8"))
        indexjson=open(bsd+"/mydocs/"+data["name"]+"/index.json","r")
        indexjsondata=json.loads(indexjson.read())
        indexjson.close()
        os.remove(bsd+"/mydocs/"+data["name"]+"/html/"+indexjsondata["docs"][data["number"]]["uuid"]+".html")
        del indexjsondata["docs"][data["number"]]
        indexjson=open(bsd+"/mydocs/"+data["name"]+"/index.json","w")
        indexjson.write(json.dumps(indexjsondata))
        indexjson.close()
        return indexjsondata

def searchtree(tobject,data):
    if(len(tobject["contents"])!=0 and (tobject["enname"] in data["contentsen"])):
        tobject,data=searchtree(tobject["contents"][0],data["contents"][data["contentsen"].index(tobject["enname"])])
    return tobject,data
@app.route("/save/content",methods=["POST","PUT","PATCH","DELETE"])
def editcontent():
    data=json.loads(flask.request.data.decode("utf-8"))
    if flask.request.method=="POST":
        indexjson=open(bsd+"/mydocs/"+data["name"]+"/index.json","r")
        indexjsondata=json.loads(indexjson.read())
        indexjson.close()
        rdata,rijd=searchtree(data["contents"][0],indexjsondata["contents"])
        if(rdata in rijd["contentsen"]):
            return '{"msg":"英文名称不能重复！"}',400
        if(sum((i in rdata["enname"]) for i in '<>?:"|/\\*')):
            return '{"msg":"英文名称不得有诡异字符！"}',400
        rijd["contents"].append(rdata)
        rijd["contentsen"].append(rdata["enname"])
        indexjson=open(bsd+"/mydocs/"+data["name"]+"/index.json","w")
        indexjson.write(json.dumps(indexjsondata))
        indexjson.close()
        return indexjsondata
    if flask.request.method=="PUT":
        indexjson=open(bsd+"/mydocs/"+data["name"]+"/index.json","r")
        indexjsondata=json.loads(indexjson.read())
        indexjson.close()
        rdata,rijd=searchtree(data["contents"][0],indexjsondata["contents"])
        rijd["contents"][rijd["contentsen"].index(rdata["enname"])]["url"]=rdata["url"]
        indexjson=open(bsd+"/mydocs/"+data["name"]+"/index.json","w")
        indexjson.write(json.dumps(indexjsondata))
        indexjson.close()
        return indexjsondata
    if flask.request.method=="PATCH":
        indexjson=open(bsd+"/mydocs/"+data["name"]+"/index.json","r")
        indexjsondata=json.loads(indexjson.read())
        indexjson.close()
        rdata,rijd=searchtree(data["contents"][0],indexjsondata["contents"])
        if(rdata in rijd["contentsen"]):
            return '{"msg":"英文名称不能重复！"}',400
        rijd["contents"][rijd["contentsen"].index(rdata["enname"])]["name"]=rdata["name"]
        # rijd["contents"][rijd["contentsen"].index(rdata["enname"])]["enname"]=rdata["newenname"]
        # rijd["contentsen"][rijd["contentsen"].index(rdata["enname"])]=rdata["newenname"]
        indexjson=open(bsd+"/mydocs/"+data["name"]+"/index.json","w")
        indexjson.write(json.dumps(indexjsondata))
        indexjson.close()
        return indexjsondata
    if flask.request.method=="DELETE":
        indexjson=open(bsd+"/mydocs/"+data["name"]+"/index.json","r")
        indexjsondata=json.loads(indexjson.read())
        indexjson.close()
        rdata,rijd=searchtree(data["contents"][0],indexjsondata["contents"])
        del rijd["contents"][rijd["contentsen"].index(rdata["enname"])]
        del rijd["contentsen"][rijd["contentsen"].index(rdata["enname"])]
        indexjson=open(bsd+"/mydocs/"+data["name"]+"/index.json","w")
        indexjson.write(json.dumps(indexjsondata))
        indexjson.close()
        return indexjsondata


headhtm=open(bsd+"/head.htmle","rb")
endhtm=open(bsd+"/end.htmle","rb")
headhtml=headhtm.read()
endhtml=endhtm.read()
headhtm.close()
endhtm.close()

def mkmenu(contents,bsds,enname,name):
    for a in contents["contents"]:
        os.makedirs(bsds+"\\page\\"+enname+"\\"+a["enname"],exist_ok=True)
        if(a["url"]!=None):
            if(a["url"][:7]=="uuid://"):
                data1=open(bsds+"\\page\\"+enname+"\\"+a["enname"]+"\\index.html","w",encoding='utf-8-sig')
                data2=open(bsd+"/mydocs/"+name+"/html/"+a["url"][7:]+".html","rb")
                data2r=data2.read()
                data2r=headhtml+data2r
                data2r+=endhtml
                data2.close()
                data1.write(data2r.decode())
                data1.close()
        if(len(a["contentsen"])!=0):
            mkmenu(a,bsds,enname+"\\"+a["enname"],name)
        
@app.route("/summon/docs")
def summondocs():
    name=flask.request.args.get("name")
    indexjson=open(bsd+"/mydocs/"+name+"/index.json","r")
    indexjsondata=json.loads(indexjson.read())
    indexjson.close()
    os.makedirs(bsd+"/output/"+name,exist_ok=True)
    os.makedirs(bsd+"/output/"+name+"/page",exist_ok=True)
    os.makedirs(bsd+"/output/"+name+"/js",exist_ok=True)
    hl=open(bsd+"/output/"+name+"/js/highlight.js","wb")
    hldata=open(bsd+"/js/highlight.js","rb")
    hl.write(hldata.read())
    hl.close()
    hldata.close()
    hl=open(bsd+"/output/"+name+"/js/default.css","wb")
    hldata=open(bsd+"/js/default.css","rb")
    hl.write(hldata.read())
    hl.close()
    hldata.close()
    hl=open(bsd+"/output/"+name+"/index.html","wb")
    hldata=open(bsd+"/output.html","rb")
    hl.write(hldata.read())
    hl.close()
    hldata.close()
    hl=open(bsd+"/output/"+name+"/indexphone.html","wb")
    hldata=open(bsd+"/outputphone.html","rb")
    hl.write(hldata.read())
    hl.close()
    hldata.close()
    contents=indexjsondata["contents"]
    js=open(bsd+"\\output\\"+name+"\\contents.js","w")
    js.write("let contents="+json.dumps(contents))
    js.close()
    mkmenu(contents,bsd+"\\output\\"+name,"",name)
    return bsd+"\\output\\"+name
        
@app.route("/")
def openpage():
    return open(bsd+"/selectpage.html","rb").read()

@app.route("/getdocs")
def getdocs():
    f=open(bsd+"/mydocs/index.json","rb")
    data=f.read()
    f.close()
    return data


@app.route("/creatework")
def creatework():
    name=flask.request.args.get("name")
    if(sum((i in name) for i in '<>?:"|/\\*')):
        return '{"msg":"名称不得有诡异字符！"}',400
    f=open(bsd+"/mydocs/index.json","rb")
    data=json.loads(f.read())
    f.close()
    if(name in data["docs"]):
        return '{"msg":"名称不能重复！"}',400
    os.makedirs(bsd+"\\mydocs\\"+name+"\\html",exist_ok=True)
    f1=open(bsd+"\\mydocs\\"+name+"\\index.json","wb")
    f2=open(bsd+"\\exampledocs\\exampledocs\\index.json","rb")
    f1.write(f2.read())
    f1.close()
    f2.close()
    data["docs"].append(name)
    f=open(bsd+"/mydocs/index.json","w")
    f.write(json.dumps(data))
    f.close()
    return "ok"



def run():
    app.run("0.0.0.0",port=46785)


class PageApi:
        def windowopen(self,name,url,fs):
            webview.create_window(title=name,url=url,width=1600,height=900)





runapp=threading.Thread(target=run,daemon=True)
runapp.start()

webview.create_window("SaSa讲知识文档编辑器","http://localhost:46785/",width=1200,height=800,resizable=False,js_api=PageApi())
webview.start()