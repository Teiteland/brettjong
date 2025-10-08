# tidtaker_gui.py

import tkinter as tk
from tkinter import messagebox
import time
import csv
import os

# --- Klasse for spiller ---
class Spiller:
    def __init__(self, navn, maks_tid=60*60):
        self.navn = navn
        self.total_tid = 0
        self.start_tid = None
        self.aktiv = False
        self.maks_tid = maks_tid # totalt tilgjengelig tid i sekunder
        

# --- GUI-klassen ---
class SpillGUI:
    def __init__(self, root, spiller_navn_liste, spillnavn="Malediction"):
        self.root = root
        self.spillere = {navn: Spiller(navn, maks_tid=60*60) for navn in spiller_navn_liste}
        self.spiller_rekkefølge = spiller_navn_liste
        self.aktiv_index = -1
        self.tidsetiketter = {}  # For å holde referanser til etikettene
        self.spillnavn = spillnavn
        self.root.title("Tidtaker for brettspill")
       
        # ... opprettelse av spillerknapper og etiketter ...
        row = 0
        for navn in spiller_navn_liste:
            tk.Label(root, text=navn).grid(row=row, column=0)
            #tk.Button(root, text="Start", command=lambda n=navn: self.start_tid(n)).grid(row=row, column=1) | knapp per person
            #tk.Button(root, text="Stopp", command=lambda n=navn: self.stopp_tid(n)).grid(row=row, column=2) | knapp per person
            etikett = tk.Label(root, text="60:00")
            etikett.grid(row=row, column=1)
            self.tidsetiketter[navn] = etikett

            row += 1

        # Start- og Neste-spille-knapp
        self.start_knapp = tk.Button(root, text="Start", command=self.start_spill)
        self.start_knapp.grid(row = row, column = 0)

        self.neste_knapp = tk.Button(root, text="Neste spiller", command=self.neste_spiller, state="disabled")
        self.neste_knapp.grid(row=row, column=1)

        # Ny runde-knapp
        self.ny_runde_knapp = tk.Button(root, text="Ny runde", command=self.ny_runde)
        self.ny_runde_knapp.grid(row=row,column=2)

        #Lagre-knapp
        tk.Button(root, text="Lagre logg", command=self.lagre_logg).grid(row=row, column=3)

        #Rundeteller & trekkteller
        self.runde = 0
        self.trekk = 0

        self.runde_label = tk.Label(root, text=f"Runde: {self.runde}")
        self.runde_label.grid(row=row+1, column=0)

        self.trekk_label = tk.Label(root, text = f"Trekk: {self.trekk}")
        self.trekk_label.grid(row=row+1, column=1)


        self.oppdater_tid_gui()  # Starter automatisk oppdatering av tid i GUI

    def start_tid(self, navn):
        if self.aktiv_spiller:
            messagebox.showwarning("Feil", f"{self.aktiv_spiller} har allerede aktiv tid.")
            return
        spiller = self.spillere[navn]
        spiller.start_tid = time.time()
        spiller.aktiv = True
        self.aktiv_spiller = navn

    def stopp_tid(self, navn):
        spiller = self.spillere[navn]
        if spiller.aktiv and spiller.start_tid:
            brukt_tid = time.time() - spiller.start_tid
            spiller.total_tid += brukt_tid
            spiller.start_tid = None
            spiller.aktiv = False
            self.aktiv_spiller = None
            messagebox.showinfo("Tid registrert", f"{navn} brukte {brukt_tid:.2f} sekunder.")

            #Oppdaterer etiketten når tiden stoppes            
            gjenværende = spiller.maks_tid - spiller.total_tid
            minutter = int(gjenværende // 60)
            sekunder = int(gjenværende % 60)
            self.tidsetiketter[navn].config(text=f"{minutter:02}:{sekunder:02}")


    
    def lagre_logg(self):
        #lag filnavn basert på spillnavn og spillerne
        spiller_navn_liste = [spiller.navn.replace(" ", "") for spiller in self.spillere.values()] #spiller.navn.replace(" ", "") fjerner mellomrom i navn (så filnavnet blir gyldig).
        filnavn = f"{self.spillnavn}_" + "_".join(spiller_navn_liste) + ".csv" #"_".join(...) setter sammen alle navn med understrek.
        fil_finnes = os.path.exists(filnavn)
        fil_tom = not fil_finnes or os.path.getsize(filnavn) == 0

        with open(filnavn, "a", newline='') as fil:  # 'a' for append-modus
            writer = csv.writer(fil)
            
            # Skriv overskrift kun hvis filen er ny eller tom
            if fil_tom:
                writer.writerow(["Spiller", "Total tid (sekunder)", "Spill", "Runde", "Trekk"])
            
            nå = time.time() #Hent nåværende tidspunkt én gang 

            # Skriv data for alle spillere
            for spiller in self.spillere.values():
                #Beregn total tid inkludert pågående trekk
                if spiller.aktiv and spiller.start_tid:
                    pågående_tid = nå - spiller.start_tid
                else:
                    pågående_tid = 0
                total_tid = spiller.total_tid + pågående_tid
                
                writer.writerow([spiller.navn, round(total_tid, 2), self.spillnavn, self.runde, self.trekk])
        
        messagebox.showinfo("Lagret", f"Logg lagret i '{filnavn}'") #print til skerm at lagring er utført

            
    def oppdater_tid_gui(self):
        for navn, spiller in self.spillere.items():
            if spiller.aktiv and spiller.start_tid:
                nå = time.time()
                brukt_tid = nå - spiller.start_tid
                total = spiller.total_tid + brukt_tid
            else:
                total = spiller.total_tid

            gjenværende = max(0, spiller.maks_tid - total)
            minutter = int(gjenværende // 60)
            sekunder = int(gjenværende % 60)
            self.tidsetiketter[navn].config(text=f"{minutter:02}:{sekunder:02}")
        
        self.root.after(1000, self.oppdater_tid_gui)

    def start_spill(self):
        if self.aktiv_index == -1:
            self.aktiv_index = 0 # Spillet er startet ved verdi 0.
            self.runde += 1 #teller første runde
            self.trekk += 1 #teller første trekk

            # Oppdater etiketter med en gang
            self.runde_label.config(text=f"Runde: {self.runde}")
            self.trekk_label.config(text=f"Trekk: {self.trekk}")

            self.start_tid_for_spiller(self.spiller_rekkefølge[self.aktiv_index])
            self.start_knapp.config(state="disabled")
            self.neste_knapp.config(state="normal")

    def neste_spiller(self):
        nåværende_navn = self.spiller_rekkefølge[self.aktiv_index]
        self.stopp_tid_for_spiller(nåværende_navn)
        
        self.aktiv_index = (self.aktiv_index + 1) % len(self.spiller_rekkefølge)
        neste_navn = self.spiller_rekkefølge[self.aktiv_index]
        self.start_tid_for_spiller(neste_navn)

        self.trekk += 1 #Øk antall trekk, men ikke runde
        self.trekk_label.config(text=f"Trekk: {self.trekk}")


    def start_tid_for_spiller(self, navn):
        spiller = self.spillere[navn]
        spiller.start_tid = time.time()
        spiller.aktiv = True


    def stopp_tid_for_spiller(self, navn):
        spiller = self.spillere[navn]
        if spiller.aktiv and spiller.start_tid:
            brukt_tid = time.time() - spiller.start_tid
            spiller.total_tid += brukt_tid
            spiller.start_tid = None
            spiller.aktiv = False

#Rundeøkning
    def ny_runde(self):
        #stopp aktiv spiller hvis noen er aktiv
        if self.aktiv_index != -1:
            nåværende_navn = self.spiller_rekkefølge[self.aktiv_index]
            self.stopp_tid_for_spiller(nåværende_navn)

        #Øk rundeteller
        self.runde += 1
        self.runde_label.config(text=f"Runde: {self.runde}")

        #Deaktiver Neste spiller-knappen midlertidig
        self.neste_knapp.config(state="disabled")

        #Vis spillervalg for ny runde
        self.vis_spillervalg_for_ny_runde()

    def vis_spillervalg_for_ny_runde(self):
        #Lag nytt vindu for valg
        valg_vindu = tk.Toplevel(self.root)
        valg_vindu.title("Velg startspiller for ny runde")
        valg_vindu.geometry("300x200")

        tk.Label(valg_vindu, text="Hvem skal starte runden").pack(pady=10)

        for navn in self.spiller_rekkefølge:
            knapp = tk.Button(valg_vindu, text=navn, command=lambda n=navn,v=valg_vindu: self.start_ny_runde_med_spiller(n,v))
            knapp.pack(pady=5)

    #Start ny runde med valgt spiller
    def start_ny_runde_med_spiller(self, navn, vindu):
        #Lukk valg-vinduet
        vindu.destroy()

        #sett aktiv spiller
        self.aktiv_index = self.spiller_rekkefølge.index(navn)
        self.trekk += 1
        self.trekk_label.config(text=f"Trekk {self.trekk}")

        #Start tid for valgt spiller
        self.start_tid_for_spiller(navn)

        #aktiver neste spiller-knappen igjen
        self.neste_knapp.config(state="normal")



# --- Start applikasjonen ---
if __name__ == "__main__":
    spillere = ["Spiller 1", "Spiller 2", "Spiller 3"]
    root = tk.Tk()
    app = SpillGUI(root, spillere)
    root.mainloop()

    