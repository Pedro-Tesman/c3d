from CanvasClass import *
from Geometrics import *

app = tk.Tk()

c = Canvas(app)
e = Espaço()
r = Receptor(Ponto3D(0,0,-6),Ponto3D(0,0,0), e,1,300,0.5)

e.addForma(Polígono3D(
            Ponto3D(-2,-2, 0),
            Ponto3D(-2,2, 0),
            Ponto3D(2,2, 0),
            Ponto3D(2,-2, 0),

            Ponto3D(-2,-2, 4),
            Ponto3D(-2,2, 4),
            Ponto3D(2,2, 4),
            Ponto3D(2,-2, 4),
            renderOrders= [
                RenderOrder(0,1,2,3, inColor='white', outColor='red'), # front
                RenderOrder(0,1,5,4, inColor='gray', outColor='red'), # left
                RenderOrder(2,3,7,6, inColor='red', outColor='red'), # down
                RenderOrder(1,2,6,5, inColor='red', outColor='red'), # up
                RenderOrder(0,3,7,4, inColor='gray', outColor='red'), # right
                RenderOrder(4,5,6,7, inColor='white', outColor='red'), # back
            ]
            ))

offset = Ponto3D(0,4,0)
e.addForma(Polígono3D(
            Ponto3D(-2,-2, 1) + offset,
            Ponto3D(-2,2, 1) + offset,
            Ponto3D(2,2, 1) + offset,
            Ponto3D(2,-2, 1) + offset,
            Ponto3D(-2,-2, 3) + offset,
            Ponto3D(-2,2, 3) + offset,
            Ponto3D(2,2, 3) + offset,
            Ponto3D(2,-2, 3) + offset,
            renderOrders= [
                RenderOrder(0,1,2,3, inColor='yellow', outColor='black'), # front
                RenderOrder(0,1,5,4, inColor='pink', outColor='black'), # left
                RenderOrder(2,3,7,6, inColor='yellow', outColor='black'), # down
                RenderOrder(1,2,6,5, inColor='yellow', outColor='black'), # up
                RenderOrder(0,3,7,4, inColor='pink', outColor='black'), # right
                RenderOrder(4,5,6,7, inColor='yellow', outColor='black'), # back
            ]
            ))

offset = Ponto3D(0,0,-10)
e.addForma(Polígono3D(
            Ponto3D(-2,-2, 1) + offset,
            Ponto3D(-2,2, 1) + offset,
            Ponto3D(2,2, 1) + offset,
            Ponto3D(2,-2, 1) + offset,
            Ponto3D(-2,-2, 3) + offset,
            Ponto3D(-2,2, 3) + offset,
            Ponto3D(2,2, 3) + offset,
            Ponto3D(2,-2, 3) + offset,
            renderOrders= [
                RenderOrder(0,1,2,3, inColor='yellow', outColor='black'), # front
                RenderOrder(0,1,5,4, inColor='pink', outColor='black'), # left
                RenderOrder(2,3,7,6, inColor='yellow', outColor='black'), # down
                RenderOrder(1,2,6,5, inColor='yellow', outColor='black'), # up
                RenderOrder(0,3,7,4, inColor='pink', outColor='black'), # right
                RenderOrder(4,5,6,7, inColor='yellow', outColor='black'), # back
            ]
            ))

offset = Ponto3D(20,0,200)
e.addForma(Polígono3D(
            Ponto3D(-2,-2, 1) * 10 + offset,
            Ponto3D(-2,2, 1) * 10 + offset,
            Ponto3D(2,2, 1) * 10 + offset,
            Ponto3D(2,-2, 1) * 10 + offset,
            Ponto3D(-2,-2, 3) * 10 + offset,
            Ponto3D(-2,2, 3) * 10 + offset,
            Ponto3D(2,2, 3) * 10 + offset,
            Ponto3D(2,-2, 3) * 10 + offset,
            renderOrders= [
                RenderOrder(0,1,2,3, inColor='yellow', outColor='black'), # front
                RenderOrder(0,1,5,4, inColor='yellow', outColor='black'), # left
                RenderOrder(2,3,7,6, inColor='yellow', outColor='black'), # down
                RenderOrder(1,2,6,5, inColor='yellow', outColor='black'), # up
                RenderOrder(0,3,7,4, inColor='yellow', outColor='black'), # right
                RenderOrder(4,5,6,7, inColor='yellow', outColor='black'), # back
            ]
            ))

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

    c.delete(*c.find_all())
    if r.worldToScreenRender() == []: print("Nenhum objeto em campo de visão!"); return
    c.drawn(r.worldToScreenRender())

app.bind_all("w",func=nextFrame)
app.bind_all("a",func=nextFrame)
app.bind_all("s",func=nextFrame)
app.bind_all("d",func=nextFrame)
app.bind_all("q",func=nextFrame)
app.bind_all("e",func=nextFrame)

tk.mainloop()