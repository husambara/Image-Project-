"""Tkinter interface for the classical image enhancement semester project."""
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime
from pathlib import Path
import numpy as np
from PIL import Image, ImageTk
from tools.pipeline import load_gray, process, save_run, read_config

LABELS={
    "Final pipeline":"pipeline","Gamma correction":"gamma","Contrast stretching":"contrast",
    "Histogram equalization":"equalize","Mean filter":"mean","Median filter":"median",
    "Gaussian filter":"gaussian","Ideal low-pass":"lowpass","Ideal high-pass":"highpass"
}
PARAMETERS={
    "gamma":[("gamma","Gamma","0.5")],
    "mean":[("size","Kernel size","3")],
    "median":[("size","Kernel size","3")],
    "gaussian":[("size","Kernel size","3"),("sigma","Sigma","0.8")],
    "lowpass":[("cutoff","Cutoff / min dimension","0.10")],
    "highpass":[("cutoff","Cutoff / min dimension","0.10")]
}


class ImageApp:
    def __init__(self,root):
        self.root=root
        root.title("Image Enhancement & Restoration")
        root.geometry("1100x720")
        root.minsize(740,520)
        self.source=None
        self.image=None
        self.result=None
        self.stages=[]
        self.settings={}
        self.preview_refs={}
        self.graphs=[]
        self.method=tk.StringVar(value="Final pipeline")
        self.status=tk.StringVar(value="Open an image to begin.")
        self.param_vars={}
        root.columnconfigure(0,weight=1)
        root.rowconfigure(1,weight=1)
        controls=ttk.Frame(root,padding=12)
        controls.grid(row=0,column=0,sticky="ew")
        ttk.Button(controls,text="Open image",command=self.open_image).grid(row=0,column=0,padx=(0,8))
        self.selector=ttk.Combobox(controls,textvariable=self.method,values=list(LABELS),state="readonly",width=24)
        self.selector.grid(row=0,column=1,padx=5)
        self.selector.bind("<<ComboboxSelected>>",lambda _event:self.update_parameters())
        self.params=ttk.Frame(controls)
        self.params.grid(row=0,column=2,padx=8,sticky="w")
        ttk.Button(controls,text="Process",command=self.run).grid(row=0,column=3,padx=5)
        ttk.Button(controls,text="Save outputs",command=self.save).grid(row=0,column=4,padx=5)
        self.update_parameters()
        panel=ttk.Frame(root,padding=(12,4))
        panel.grid(row=1,column=0,sticky="nsew")
        for c in (0,1):panel.columnconfigure(c,weight=1,uniform="preview")
        panel.rowconfigure(1,weight=1)
        ttk.Label(panel,text="Original grayscale",font=("TkDefaultFont",13,"bold")).grid(row=0,column=0,pady=5)
        ttk.Label(panel,text="Processed image",font=("TkDefaultFont",13,"bold")).grid(row=0,column=1,pady=5)
        self.before=ttk.Label(panel,anchor="center",relief="sunken",text="No image")
        self.after=ttk.Label(panel,anchor="center",relief="sunken",text="No result")
        self.before.grid(row=1,column=0,sticky="nsew",padx=5,pady=5)
        self.after.grid(row=1,column=1,sticky="nsew",padx=5,pady=5)
        panel.bind("<Configure>",lambda _event:self.refresh_previews())
        footer=ttk.Frame(root,padding=12)
        footer.grid(row=2,column=0,sticky="ew")
        ttk.Button(footer,text="Histograms",command=self.show_histograms).pack(side="left",padx=(0,6))
        ttk.Button(footer,text="Frequency spectra",command=self.show_spectra).pack(side="left",padx=6)
        ttk.Label(footer,textvariable=self.status,wraplength=680).pack(side="left",padx=12)

    def update_parameters(self):
        for child in self.params.winfo_children():child.destroy()
        self.param_vars={}
        method=LABELS[self.method.get()]
        for i,(name,label,default) in enumerate(PARAMETERS.get(method,[])):
            ttk.Label(self.params,text=label).grid(row=0,column=i*2,padx=3)
            var=tk.StringVar(value=default)
            self.param_vars[name]=var
            if name=="size":
                ttk.Combobox(self.params,textvariable=var,values=("3","5","7"),state="readonly",width=4).grid(row=0,column=i*2+1)
            else:
                ttk.Entry(self.params,textvariable=var,width=7).grid(row=0,column=i*2+1)

    def open_image(self):
        path=filedialog.askopenfilename(filetypes=[("Images","*.png *.jpg *.jpeg *.bmp *.tif *.tiff *.webp"),("All files","*.*")])
        if not path:return
        try:
            image=load_gray(path)
        except (OSError,ValueError) as err:
            messagebox.showerror("Cannot read image",str(err));return
        self.source=path
        self.image=image
        self.result=None
        self.stages=[]
        self.settings={}
        self.status.set(f"Opened {Path(path).name} ({image.shape[1]} × {image.shape[0]}).")
        self.refresh_previews()

    def show_image(self,label,array,key,placeholder):
        if array is None:
            label.configure(image="",text=placeholder)
            self.preview_refs.pop(key,None)
            return
        size=(max(100,label.winfo_width()-10),max(100,label.winfo_height()-10))
        preview=Image.fromarray(array)
        preview.thumbnail(size,Image.Resampling.LANCZOS)
        photo=ImageTk.PhotoImage(preview)
        self.preview_refs[key]=photo
        label.configure(image=photo,text="")

    def refresh_previews(self):
        if hasattr(self,"before"):
            self.show_image(self.before,self.image,"before","No image")
            self.show_image(self.after,self.result,"after","No result")

    def run(self):
        if self.image is None:
            messagebox.showinfo("Choose an image","Open an image first.");return
        try:
            method=LABELS[self.method.get()]
            settings={k:(int(v.get()) if k=="size" else float(v.get())) for k,v in self.param_vars.items()}
            self.status.set("Processing...")
            self.root.update_idletasks()
            result,stages=process(self.image,method,**settings)
            self.result,self.stages=result,stages
            self.settings={"image":self.source,"method":method,**settings}
            if method=="pipeline":self.settings["frozen_config"]=read_config()
            self.refresh_previews()
            self.status.set("Processed. Save outputs or inspect histograms/spectra.")
        except (OSError,ValueError,TypeError) as err:
            self.status.set("Processing failed.")
            messagebox.showerror("Invalid operation or settings",str(err))

    def save(self):
        if self.result is None:
            messagebox.showinfo("No result","Process an image first.");return
        folder=filedialog.askdirectory(title="Select output parent folder")
        if not folder:return
        target=Path(folder)/("image_run_"+datetime.now().strftime("%Y%m%d_%H%M%S_%f"))
        try:
            save_run(target,self.image,self.result,self.stages,self.settings)
        except (OSError,ValueError) as err:
            messagebox.showerror("Save failed",str(err));return
        self.status.set("Saved "+str(target))
        messagebox.showinfo("Saved",str(target))

    def graph_window(self,fig,title):
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        win=tk.Toplevel(self.root);win.title(title)
        canvas=FigureCanvasTkAgg(fig,master=win)
        canvas.draw();canvas.get_tk_widget().pack(fill="both",expand=True)
        self.graphs.append(canvas)
        win.protocol("WM_DELETE_WINDOW",lambda:(self.graphs.remove(canvas),win.destroy()))

    def show_histograms(self):
        if self.result is None:
            messagebox.showinfo("No result","Process an image first.");return
        from matplotlib.figure import Figure
        fig=Figure(figsize=(8,3.5),layout="constrained")
        axes=fig.subplots(1,2)
        counts=[np.bincount(a.ravel(),minlength=256) for a in (self.image,self.result)]
        ymax=max(c.max() for c in counts)*1.05
        for ax,c,title in zip(axes,counts,["Input","Result"]):
            ax.bar(np.arange(256),c,width=1)
            ax.set(title=title,xlabel="Intensity",ylabel="Pixel count",xlim=(0,255),ylim=(0,ymax))
        self.graph_window(fig,"Intensity histograms")

    def show_spectra(self):
        info=next((d for _,_,d in self.stages if "spectrum_before" in d),None)
        if info is None:
            messagebox.showinfo("No spectrum","Select a frequency filter and process an image.");return
        from matplotlib.figure import Figure
        fig=Figure(figsize=(8,4),layout="constrained")
        vmax=info["spectrum_before"].max()
        for ax,key,title in zip(fig.subplots(1,2),["spectrum_before","spectrum_after"],["Before","After"]):
            ax.imshow(info[key],cmap="gray",vmin=0,vmax=vmax)
            ax.set_title(title+" log magnitude");ax.axis("off")
        self.graph_window(fig,"Centered DFT magnitude")


if __name__=="__main__":
    root=tk.Tk()
    ImageApp(root)
    root.mainloop()
