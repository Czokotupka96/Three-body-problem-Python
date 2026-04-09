import numpy as np
import matplotlib.pyplot as plt
import os
import csv
from matplotlib import animation

CONST_G = 6.6734015*(10**(-11))
CONST_M = 5.97*(10**24)
dt=60*60*24
CONST_L = 1e9
CONST_V = 5e2
epsilon = 1e9

class cialo:
    def __init__(self, masa, pozycja_x, pozycja_y, predkosc_x, predkosc_y):
        self.masa = masa
        self.poz_x = pozycja_x
        self.poz_y = pozycja_y
        self.v_x = predkosc_x
        self.v_y = predkosc_y

    def update_xy(self):
        self.poz_x += self.v_x*dt
        self.poz_y += self.v_y*dt

    def update_v(self, sila):
        self.v_x += (sila["X"]/self.masa)*dt
        self.v_y += (sila["Y"]/self.masa)*dt

    #do testowania
    def __str__(self):
        return f"Cialo: masa {self.masa}, xy {self.poz_x} {self.poz_y}, v {self.v_x} {self.v_y}"

def odczytywanie(sciezka) :
     #pobranie tesktu
    if ((not os.path.exists(sciezka)) or (not os.path.isfile(sciezka))):
        print("Plik nie istnieje")
        exit(1)
    else:
        print("Plik istnieje")
        with open(sciezka, "r") as file:
            wynik = []
            content = csv.reader(file)
            for line in content:
                wynik.append(line)
            return wynik
        
def oblicz_sile(cialko1, cialko2, cialko3):

    def sila_miedzy_cialami(cialkoA, cialkoB):
        dx = cialkoB.poz_x - cialkoA.poz_x
        dy = cialkoB.poz_y - cialkoA.poz_y
        r = np.sqrt(dx**2 + dy**2)
        r_soft = np.sqrt(r**2 + epsilon**2)
        sila = CONST_G * cialkoA.masa * cialkoB.masa / r_soft**2
        return {"X": sila * (dx / r_soft), "Y": sila * (dy / r_soft)}

    sila_12 = sila_miedzy_cialami(cialko1, cialko2)
    sila_13 = sila_miedzy_cialami(cialko1, cialko3)

    sila_x = sila_12["X"] + sila_13["X"]
    sila_y = sila_12["Y"] + sila_13["Y"]

    return {"X": sila_x, "Y": sila_y}

sciezka = input("Podaj scieżkę do pliku, w którym się znajdują się dane początkowe: ")
dane_poczatkowe = np.array(odczytywanie(sciezka), dtype=float) #masa,x,y, v

#print(f"{dane_poczatkowe}")

dane_poczatkowe[:,0] = CONST_M * dane_poczatkowe[:,0]
dane_poczatkowe[:,1] = CONST_L * dane_poczatkowe[:,1]
dane_poczatkowe[:,2] = CONST_L * dane_poczatkowe[:,2]
dane_poczatkowe[:,3] = CONST_V * dane_poczatkowe[:,3]
dane_poczatkowe[:,4] = CONST_V * dane_poczatkowe[:,4]
#dane podane są przeskalowane, dana m=3 to tak naprawde 3*M, a x=3 to defacto 3*L, a v=2 to v*...
print(f"{dane_poczatkowe}")

cialo_1 = cialo(*dane_poczatkowe[0])
cialo_2 = cialo(*dane_poczatkowe[1])
cialo_3 = cialo(*dane_poczatkowe[2])
ciala = [cialo_1, cialo_2, cialo_3]

print(cialo_1)
print(cialo_2)
print(cialo_3)
#do testowania
#print(f"Oto dt {dt}")

#symulujemy jakies miliony lat:
T_sym = dt*(10**3)
t = np.arange(0, T_sym, dt) 
x1=np.array([])
x2=np.array([])
x3=np.array([])
y1=np.array([])
y2=np.array([])
y3=np.array([])

for i in t:

    sila_1 = oblicz_sile(cialo_1, cialo_2, cialo_3)
    sila_2 = oblicz_sile(cialo_2, cialo_1, cialo_3)
    sila_3 = oblicz_sile(cialo_3, cialo_1, cialo_2)

    cialo_1.update_v(sila_1)
    cialo_2.update_v(sila_2)
    cialo_3.update_v(sila_3)

    cialo_1.update_xy()
    cialo_2.update_xy()
    cialo_3.update_xy()

    x1 = np.append(x1, cialo_1.poz_x)
    x2 = np.append(x2, cialo_2.poz_x)
    x3 = np.append(x3, cialo_3.poz_x)
    y1 = np.append(y1, cialo_1.poz_y)
    y2 = np.append(y2, cialo_2.poz_y)
    y3 = np.append(y3, cialo_3.poz_y)

    #print(cialo_1)
    #print(cialo_2)
    #print(cialo_3)


def animate(i):
    ln1.set_data([x1[i]], [y1[i]])  # Teraz przekazujemy listy
    ln2.set_data([x2[i]], [y2[i]])
    ln3.set_data([x3[i]], [y3[i]])

fig, ax = plt.subplots(1, 1, figsize=(8, 8))
ax.grid()

# Kolory dla ciał
ln1, = plt.plot([], [], 'ro', lw=3, markersize=6)  # Czerwony
ln2, = plt.plot([], [], 'bo', lw=3, markersize=6)  # Niebieski
ln3, = plt.plot([], [], 'ko', lw=3, markersize=6)  # Czarny

# Ustawienia osi
ax.set_ylim(-10 * CONST_L, 10 * CONST_L)
ax.set_xlim(-10 * CONST_L, 10 * CONST_L)

# Animacja kropkami
ani = animation.FuncAnimation(fig, animate, frames=len(t), interval=2, repeat=False)
ani.save('plan.gif', writer='pillow', fps=30)

# Wykres trajektorii
fig, ax = plt.subplots(1, 1, figsize=(8, 8))
ax.grid()

# Cienkie linie dla trajektorii
ax.plot(x1, y1, 'r-', alpha=0.5, lw=0.5)  # Trajektoria ciała 1 (czerwony)
ax.plot(x2, y2, 'b-', alpha=0.5, lw=0.5)  # Trajektoria ciała 2 (niebieski)
ax.plot(x3, y3, 'k-', alpha=0.5, lw=0.5)  # Trajektoria ciała 3 (czarny)

# Ustawienia osi
ax.set_ylim(-10 * CONST_L, 10 * CONST_L)
ax.set_xlim(-10 * CONST_L, 10 * CONST_L)

# Zapisanie trajektorii do PNG
plt.savefig('trajektorie.png', dpi=300)