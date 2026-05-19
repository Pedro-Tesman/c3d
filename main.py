from Canvas3D import *
from Receptor import *
from DescritorOBJ import *
from Interface import *
from Controller import *
from Style import *

def main():
    app = tk.Tk()

    apply_theme(app)

    e = Espaço()
    r = Receptor(
            pos=Ponto3D(0,0,-6),
            rot=Ponto3D(0,0,0),
            esp=e,
            cdv=4,
            ddv=300,
            tmt=0.5,
            clipStrategyReta     = LiangBarsky(-Ponto2D.one(), Ponto2D.one()),
            clipStrategyPoligono = SutherlandHodgman(-Ponto2D.one(), Ponto2D.one())
        )

    controller = EngineController(app, e, r, EngineUI, Canvas, Canvas3D)

    app.mainloop()

if __name__ == "__main__":
    main()
