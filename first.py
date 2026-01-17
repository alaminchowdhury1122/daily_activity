# daily_tracker_dashboard_animated.py
# pip install customtkinter tkcalendar
# sudo apt install python3-tk

import customtkinter as ctk
from tkcalendar import Calendar
from datetime import datetime, timedelta
import json, os

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

DATA_FILE = "daily_activity.json"


class DailyTracker(ctk.CTk):

    def __init__(self):
        super().__init__()

        self.title("Daily Activity Tracker 2026")
        self.geometry("920x650")
        self.resizable(False, False)

        self.data = self.load_data()

        self.create_ui()
        self.load_today()


    # ---------- FILE ----------

    def load_data(self):
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE) as f:
                return json.load(f)
        return {"days": {}}

    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.data, f, indent=2)


    # ---------- UI ----------

    def create_ui(self):

        ctk.CTkLabel(self,text="Daily Activity Tracker 2026",
            font=("Segoe UI",26,"bold")).pack(pady=10)

        top = ctk.CTkFrame(self)
        top.pack(pady=5)

        ctk.CTkButton(top,text="📅 Pick Date",
            command=self.open_calendar).pack(side="left",padx=6)

        self.date_label = ctk.CTkLabel(top,text="")
        self.date_label.pack(side="left",padx=6)

        body = ctk.CTkFrame(self)
        body.pack(pady=10,padx=20,fill="both",expand=True)

        left = ctk.CTkFrame(body)
        left.pack(side="left",fill="y",padx=10)

        right = ctk.CTkFrame(body)
        right.pack(side="right",fill="both",expand=True,padx=10)

        # Habits
        self.vars={}
        habits=["Coding","Exercise","Reading"]

        for i,h in enumerate(habits):
            ctk.CTkLabel(left,text=h,font=("Segoe UI",14))\
                .grid(row=i,column=0,padx=15,pady=10,sticky="w")

            v=ctk.BooleanVar()
            ctk.CTkSwitch(left,text="",variable=v)\
                .grid(row=i,column=1)

            self.vars[h]=v

        # Smoking / spend
        ctk.CTkLabel(left,text="Cigarettes")\
            .grid(row=3,column=0,padx=15,pady=10,sticky="w")

        self.smoke=ctk.CTkEntry(left,width=120)
        self.smoke.grid(row=3,column=1)

        ctk.CTkLabel(left,text="Spending")\
            .grid(row=4,column=0,padx=15,pady=10,sticky="w")

        self.spend=ctk.CTkEntry(left,width=120)
        self.spend.grid(row=4,column=1)

        # Buttons
        ctk.CTkButton(left,text="Save",
            command=self.save_day,width=140).grid(row=5,column=0,columnspan=2,pady=10)

        ctk.CTkButton(left,text="Today",
            command=lambda:self.show_report("today"),
            width=140).grid(row=6,column=0,columnspan=2,pady=5)

        ctk.CTkButton(left,text="Weekly",
            command=lambda:self.show_report("week"),
            width=140).grid(row=7,column=0,columnspan=2,pady=5)

        ctk.CTkButton(left,text="Monthly",
            command=lambda:self.show_report("month"),
            width=140).grid(row=8,column=0,columnspan=2,pady=5)

        # Result panel
        self.result = ctk.CTkTextbox(right)
        self.result.pack(fill="both",expand=True,padx=10,pady=10)
        self.result.insert("end","📊 Reports will appear here...\n")


    # ---------- CALENDAR ----------

    def open_calendar(self):

        win=ctk.CTkToplevel(self)
        win.title("Select Date")

        cal=Calendar(win,date_pattern="yyyy-mm-dd")
        cal.pack(padx=20,pady=20)

        def pick():
            self.selected=cal.get_date()
            self.date_label.configure(text=self.selected)
            self.load_day()
            win.destroy()

        ctk.CTkButton(win,text="Select",
            command=pick).pack(pady=10)


    # ---------- LOAD ----------

    def load_today(self):
        self.selected=datetime.now().strftime("%Y-%m-%d")
        self.date_label.configure(text=self.selected)
        self.load_day()

    def load_day(self):

        d=self.data["days"].get(self.selected,{})

        for h,v in self.vars.items():
            v.set(d.get(h,False))

        self.smoke.delete(0,"end")
        self.smoke.insert(0,str(d.get("smoking","")))

        self.spend.delete(0,"end")
        self.spend.insert(0,str(d.get("spend","")))


    # ---------- SAVE ----------

    def save_day(self):

        d={}
        for h,v in self.vars.items():
            d[h]=v.get()

        try:d["smoking"]=int(self.smoke.get() or 0)
        except:d["smoking"]=0

        try:d["spend"]=int(float(self.spend.get() or 0))
        except:d["spend"]=0

        self.data["days"][self.selected]=d
        self.save_data()

        self.toast("Saved ✔")

        self.show_report("today")


    # ---------- REPORTS ----------

    def show_report(self,mode):

        base=datetime.strptime(self.selected,"%Y-%m-%d")

        if mode=="today":
            days=[self.selected]
            title="TODAY REPORT"

        elif mode=="week":
            days=[(base-timedelta(days=i))
                .strftime("%Y-%m-%d") for i in range(7)]
            title="WEEKLY REPORT"

        else:
            m=base.strftime("%Y-%m")
            days=[d for d in self.data["days"]
                if d.startswith(m)]
            title="MONTHLY REPORT"

        valid=[self.data["days"][d]
            for d in days if d in self.data["days"]]

        if not valid:
            self.animate_text(
                "⚠ No data found\n\n"
                "➡ Enter data\n"
                "➡ Press SAVE\n"
                "➡ Then view report"
            )
            return

        total=len(valid)
        habits=["Coding","Exercise","Reading"]

        text = f"{title}\n\n"

        for h in habits:
            c=sum(1 for d in valid if d.get(h))
            p=c/total*100
            text += f"{h:8} : {c} days ({p:.1f}%)\n"

        smoke=sum(d["smoking"] for d in valid)
        spend=sum(d["spend"] for d in valid)

        text += f"\nSmoking: {smoke} (avg {smoke/total:.1f}/day)\n"
        text += f"Spending: {spend} (avg {spend/total:.0f}/day)\n"

        self.animate_text(text)


    # ---------- TEXT ANIMATION ----------

    def animate_text(self,text,delay=25):

        self.result.delete("1.0","end")
        self.anim_index=0
        self.anim_text=text

        def step():
            if self.anim_index<len(self.anim_text):
                self.result.insert("end",
                    self.anim_text[self.anim_index])
                self.anim_index+=1
                self.after(delay,step)

        step()


    # ---------- TOAST ----------

    def toast(self,msg):
        lab=ctk.CTkLabel(self,text=msg,
            fg_color="green",corner_radius=8)
        lab.place(relx=0.5,rely=0.95,anchor="center")
        self.after(1500,lab.destroy)


# ---------- RUN ----------

if __name__=="__main__":
    app=DailyTracker()
    app.mainloop()
