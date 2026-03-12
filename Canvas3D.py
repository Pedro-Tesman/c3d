from CanvasClass import *
from Geometrics import *
from Receptor import *
from DescritorOBJ import *

app = tk.Tk()

c = Canvas(app)
e = Espaço()
r = Receptor(
    pos=Ponto3D(0,0,-6),
    rot=Ponto3D(0,0,0), 
    esp=e,
    cdv=29,
    ddv=300,
    tmt=0.5, 
    clipStrategyReta    =   LiangBarsky(-Ponto2D.one(), Ponto2D.one()),
    clipStrategyPoligono=   SutherlandHodgman(-Ponto2D.one(), Ponto2D.one())
    )
quadrado_impossivel = Malha([Polígono3D(
            Ponto3D(-2,-2, 0),
            Ponto3D(-2,2, 0),
            Ponto3D(2,2, 0),
            Ponto3D(2,-2, 0),
            contorno="#FF0000",
            enchimento="#00FFFF"
            )])
quase_pentagono = Malha([Polígono3D(
            Ponto3D(-1,-1, 0),
            Ponto3D(-2,2, 0),
            Ponto3D(0,4, 0),
            Ponto3D(2,2, 0),
            Ponto3D(1,-1, 0),
            )])
triangulo_isoceles = Malha([Polígono3D(
            Ponto3D(-1, 0, 0),
            Ponto3D(1, 0, 0),
            Ponto3D(1, 1, 0),
            )])

linha_transcedental = Malha([Linha3D(
            Ponto3D(0, 0, 0),
            Ponto3D(1, 0, 0),
            Ponto3D(1, 1, 0),
            Ponto3D(1, 1, 1),
            )])

cubao = Malha([Polígono3D(
            Ponto3D(-2, -2, 0),
            Ponto3D(-2, 2, 0),
            Ponto3D(2, -2, 0),
            Ponto3D(2, 2, 1),
            )])

ponto_final = Malha([Ponto3D(0,0,0)])

obj = Objeto(quadrado_impossivel, Ponto3D(2,2,2), Ponto3D.zero(), Ponto3D.one())
obj1 = Objeto(quase_pentagono, Ponto3D.zero(), Ponto3D(0,math.pi/4,math.pi/4), Ponto3D.one())
obj2 = Objeto(triangulo_isoceles, Ponto3D.one()*7, Ponto3D(0,math.pi/4,0), Ponto3D(2,1,1))
obj3 = Objeto(linha_transcedental, Ponto3D(-5,0,0), Ponto3D.zero(), Ponto3D.one())
obj4 = Objeto(ponto_final, Ponto3D(0,5,0), Ponto3D.zero(), Ponto3D.one())

e.addObjeto(obj)
e.addObjeto(obj1)
e.addObjeto(obj2)
e.addObjeto(obj3)
e.addObjeto(obj4)

#text = DescritorOBJ.objetos_para_obj(e.objetos)

#retorno = DescritorOBJ.obj_para_objeto(text)

#e.objetos.clear()

#for i in retorno: e.addObjeto(i)

c.drawn(r.worldToScreenRender())

def nextFrame(arg):
    if arg.char == 'w':
        r.pos += Ponto3D(0,0,0.1)
    if arg.char == 'a':
        r.pos += Ponto3D(0.1,0,0)
    if arg.char == 's':
        r.pos += Ponto3D(0,0,-0.1)
    if arg.char == 'd':
        r.pos += Ponto3D(-0.1,0,0)
    if arg.char == 'q':
        r.pos += Ponto3D(0,0.1,0)
    if arg.char == 'e':
        r.pos += Ponto3D(0,-0.1,0)

    if arg.char == 'i':
        r.rot += Ponto3D(0.1,0,0)
    if arg.char == 'j':
        r.rot += Ponto3D(0,0,0.1)
    if arg.char == 'k':
        r.rot += Ponto3D(-0.1,0,0)
    if arg.char == 'l':
        r.rot += Ponto3D(0,0,-0.1)
    if arg.char == 'u':
        r.rot += Ponto3D(0,0.1,0)
    if arg.char == 'o':
        r.rot += Ponto3D(0,-0.1,0)

    c.delete(*c.find_all())
    if r.worldToScreenRender() == []: print("Nenhum objeto em campo de visão!"); return
    c.drawn(r.worldToScreenRender())

app.bind_all("w",func=nextFrame)
app.bind_all("a",func=nextFrame)
app.bind_all("s",func=nextFrame)
app.bind_all("d",func=nextFrame)
app.bind_all("q",func=nextFrame)
app.bind_all("e",func=nextFrame)

app.bind_all("i",func=nextFrame)
app.bind_all("j",func=nextFrame)
app.bind_all("k",func=nextFrame)
app.bind_all("l",func=nextFrame)
app.bind_all("u",func=nextFrame)
app.bind_all("o",func=nextFrame)

tk.mainloop()