import customtkinter as ctk
from matplotlib.lines import lineStyles
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from datetime import datetime


class CustomToolbar(NavigationToolbar2Tk):
    toolitems = (
            ('Home', 'Скинути вигляд', 'home', 'home'),
            ('Pan', 'Переміщення', 'move', 'pan'),
            ('Zoom', 'Лупа', 'zoom_to_rect', 'zoom'),
            ('Save', 'Зберегти', 'filesave', 'save_figure'),
            )



class ChartsTab(ctk.CTkFrame):
    def __init__(self, master, app):
        super().__init__(master, fg_color="transparent")
        self.app = app

        
        self.grid_columnconfigure(0, weight = 0, minsize = 200)
        self.grid_columnconfigure(1, weight = 1)
        self.grid_rowconfigure(0, weight = 1)


        self.menu_frame = ctk.CTkFrame(self, fg_color = "#2b2b2b", corner_radius=10)
        self.menu_frame.grid(row = 0, column = 0, sticky = "nsew", padx = (15, 5), pady = 15)


        self.lbl_menu = ctk.CTkLabel(self.menu_frame, text = self.app.get_text("statistic", "choose_chart"), font = ("Arial", 16, "bold"))
        self.lbl_menu.pack(pady = (20, 10))




        self.btn_equity = ctk.CTkButton(
                self.menu_frame,
                text = self.app.get_text("statistic", "equity_chart"),
                command = lambda: self.show_chart("draw_equity_curve"),
                )
        self.btn_equity.pack(pady = 5, padx = 15, fill = "x")




        self.btn_pl_days = ctk.CTkButton(
                self.menu_frame,
                text = self.app.get_text("statistic", "pl_chart"),
                command = lambda: self.show_chart("draw_pl_days")
                )
        self.btn_pl_days.pack(pady = 5, padx = 15, fill = "x")




        self.btn_drawdown = ctk.CTkButton(
                self.menu_frame,
                text = self.app.get_text("statistic", "drawdown_chart"),
                command = lambda: self.show_chart("draw_drawdown_chart")
                )
        self.btn_drawdown.pack(pady = 5, padx = 15, fill = "x")


        self.btn_rr_scatter = ctk.CTkButton(
                self.menu_frame,
                text = self.app.get_text("statistic", "rr_chart"),
                command = lambda: self.show_chart("draw_rr_scatter")
                )
        self.btn_rr_scatter.pack(pady = 5, padx = 15, fill = "x")

        self.btn_long_short = ctk.CTkButton(
                self.menu_frame,
                text = self.app.get_text("statistic", "long_short_chart"),
                command = lambda: self.show_chart("draw_long_short")
                )
        self.btn_long_short.pack(pady = 5, padx = 15, fill = "x")

        self.btn_assets_profit = ctk.CTkButton(
                self.menu_frame,
                text = self.app.get_text("statistic", "assets_chart"),
                command = lambda: self.show_chart("draw_assets_profit")
                )
        self.btn_assets_profit.pack(pady = 5, padx = 15, fill = "x")


        self.btn_day_of_week = ctk.CTkButton(
                self.menu_frame,
                text = self.app.get_text("statistic", "profit_on_days"),
                command = lambda: self.show_chart("draw_day_of_week")
                )
        self.btn_day_of_week.pack(pady = 5, padx = 15, fill = "x")

        self.btn_session = ctk.CTkButton(
                self.menu_frame,
                text = self.app.get_text("statistic", "profit_on_sessions"),
                command = lambda: self.show_chart("draw_session_profit")
                )
        self.btn_session.pack(pady = 5, padx = 15, fill = "x")

        self.btn_lot_scatter = ctk.CTkButton(
                self.menu_frame,
                text = self.app.get_text("statistic", "lot_scatter"), 
                command = lambda: self.show_chart("draw_lot_scatter")
                )
        self.btn_lot_scatter.pack(pady = 5, padx = 15, fill = "x")



        self.btn_calendar = ctk.CTkButton(
                self.menu_frame,
                text = self.app.get_text("statistic", "calendar"),
                command = lambda: self.show_chart("draw_calendar_heatmap")
                )
        self.btn_calendar.pack(pady = 5, padx = 15, fill = "x")




        self.chart_frame = ctk.CTkFrame(self, fg_color = "#343638", corner_radius=10)
        self.chart_frame.grid(row = 0, column = 1, sticky = "nsew", padx = (5, 15), pady = 15)


        self.current_canvas = None
        self.current_toolbar = None


        self.show_chart("draw_equity_curve")



    def show_chart(self, name):
        self.current_chart = name
        getattr(self, name)()

    def refresh_chart(self):
        self.show_chart(self.current_chart)

    def clear_chart(self):
        if self.current_canvas:
            self.current_canvas.get_tk_widget().destroy()
            self.current_canvas = None
        if self.current_toolbar:
            self.current_toolbar.destroy()
            self.current_toolbar = None


        plt.close('all')




    def draw_equity_curve(self):
        self.clear_chart()

        trades = self.app.db.get_all_trades()
        valid_trades = []

        for trade in trades:
            if trade[10] == 1:
                try:
                    trade_date = datetime.strptime(trade[1], "%d.%m.%Y")
                except ValueError:
                    try:
                        trade_date = datetime.strptime(trade[1], "%d.%m.%y")
                    except ValueError:
                        continue
                profit = float(trade[12])
                valid_trades.append((trade_date, profit))




        valid_trades.sort(key = lambda x: x[0]) 


        equity = [0.0]

        for _, profit in valid_trades:
            equity.append(equity[-1] + profit)


        x_values = range(len(equity))


        fig, ax = plt.subplots(figsize = (8, 5), dpi = 100)
        fig.patch.set_facecolor('#343638')
        ax.set_facecolor('#2b2b2b')



        for spine in ax.spines.values():
            spine.set_color('gray')

        ax.tick_params(colors = 'white', which = 'both')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')


        line, = ax.plot(x_values, equity, color = '#2FA572', linewidth = 2, marker = 'o', markersize = 4)

        annot = ax.annotate(
                "", xy=(0,0),
                xytext=(10,10),
                textcoords="offset points",
                bbox = dict(boxstyle="round,pad=0.5", fc = "#2b2b2b",
                ec = "#2FA572", lw = 1),
                color = "white",
                fontsize = 10,
                fontweight = "bold",
                )
        annot.set_visible(False)


        ax.axhline(0, color = 'gray', linestyle = '--', linewidth = 1)

        ax.set_title(f'{self.app.get_text("statistic", "profit_dynamics")}', pad = 15, fontsize = 14, fontweight = "bold")
        ax.set_xlabel(f'{self.app.get_text("statistic", "number_of_trades")}', color = "white")
        ax.set_ylabel(f'{self.app.get_text("statistic", "equity")}', color = "white")
        ax.grid(True, color = 'gray', alpha = 0.3)


        

        def hover(event):
            if event.inaxes == ax:
                cont, ind = line.contains(event)
                if cont:
                    index = ind["ind"][0]
                    x_date, y_date = line.get_data()
                    px, py = x_date[index], y_date[index]

                    annot.xy = (px, py)


                    xlim = ax.get_xlim()
                    ylim = ax.get_ylim()


                    if px > (xlim[0] + xlim[1]) / 2:
                        x_offset = -15
                        ha = "right"
                    else:
                        x_offset = 15
                        ha = "left"

                    if py > (ylim[0] + ylim[1]) / 2:
                        y_offset = -15
                        va = "top"
                    else:
                        y_offset = 15
                        va = "bottom"



                    annot.set_position((x_offset, y_offset))
                    annot.set_ha(ha)
                    annot.set_va(va)



                    txt_trade = self.app.get_text("statistic", "trade")
                    txt_balance = self.app.get_text("statistic", "equity")

                    annot.set_text(f"{txt_trade} {px}\n{txt_balance} {py:.2f}$")
                    annot.set_visible(True)
                    fig.canvas.draw_idle()
                else:
                    if annot.get_visible():
                        annot.set_visible(False)
                        fig.canvas.draw_idle()






        fig.canvas.mpl_connect("motion_notify_event", hover)


        fig.tight_layout()


        self.current_canvas = FigureCanvasTkAgg(fig, master = self.chart_frame)
        self.current_canvas.draw()
        widget = self.current_canvas.get_tk_widget()
        widget.pack(fill = "both", expand = True, padx = 10, pady = (10, 0))


        self.current_toolbar = CustomToolbar(self.current_canvas, self.chart_frame)
        self.current_toolbar.update()
        self.current_toolbar.pack(side = "bottom", fill = "x", padx = 10, pady = 5)
        self.current_toolbar.config(background = "#343638")


        for widget in self.current_toolbar.winfo_children():
            widget.config(background = "#343638")
        self.current_toolbar._message_label.config(background = "#343638", foreground = "white")




    def refresh_text(self):
        if hasattr(self, "lbl_menu"):
            self.lbl_menu.configure(text=self.app.get_text("statistic", "choose_chart"))
            
        self.btn_equity.configure(text=self.app.get_text("statistic", "equity_chart"))
        self.btn_pl_days.configure(text=self.app.get_text("statistic", "pl_chart"))
        self.btn_drawdown.configure(text=self.app.get_text("statistic", "drawdown_chart"))
        self.btn_rr_scatter.configure(text=self.app.get_text("statistic", "rr_chart"))
        self.btn_long_short.configure(text=self.app.get_text("statistic", "long_short_chart"))
        self.btn_assets_profit.configure(text=self.app.get_text("statistic", "assets_chart"))
        self.btn_day_of_week.configure(text=self.app.get_text("statistic", "profit_on_days"))
        self.btn_session.configure(text=self.app.get_text("statistic", "profit_on_sessions"))
        self.btn_lot_scatter.configure(text=self.app.get_text("statistic", "lot_scatter"))
        self.btn_calendar.configure(text=self.app.get_text("statistic", "calendar"))





    def draw_pl_days(self):

        self.clear_chart()

        trades = self.app.db.get_all_trades()
        daily_pl = {}

        for trade in trades:
            if trade[10] == 1:
                try:
                    trade_date = datetime.strptime(trade[1], "%d.%m.%Y").date()
                except ValueError:
                    try:
                        trade_date = datetime.strptime(trade[1], "%d.%m.%y").date()
                    except ValueError:
                        continue
                profit = float(trade[12])


                if trade_date not in daily_pl:
                    daily_pl[trade_date] = 0.0
                daily_pl[trade_date] += profit




        sorted_dates = sorted(daily_pl.keys())
        x_labels = [d.strftime("%d.%m.%y") for d in sorted_dates]
        profits = [daily_pl[d] for d in sorted_dates]


        colors = ['#2FA572' if p >= 0 else '#E84A5F' for p in profits]



        fig, ax = plt.subplots(figsize = (8, 5), dpi = 100)
        fig.patch.set_facecolor('#343638')
        ax.set_facecolor('#2b2b2b')



        for spine in ax.spines.values():
            spine.set_color('gray')



        ax.tick_params(colors = 'white', which = 'both')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        ax.title.set_color('white')


        bars = ax.bar(x_labels, profits, color = colors, width = 0.4)
        ax.margins(y = 0.2)

        
        if len(x_labels) == 1:
            ax.set_xlim(-1, 1)


        ax.axhline(0, color = 'gray', linestyle = '--', linewidth = 1)


        ax.set_title(self.app.get_text('statistic', 'pl_chart'), pad = 15, fontsize = 14, fontweight = 'bold')
        ax.set_xlabel(self.app.get_text('statistic', 'date'))
        ax.set_ylabel(self.app.get_text('statistic', 'profit'))


        ax.grid(True, axis = 'y', color = 'gray', alpha = 0.3)
        plt.xticks(rotation = 45)




        annot = ax.annotate(
                text = "",
                xy = (0, 0),
                xytext = (0, 10),
                textcoords = "offset points",
                bbox = dict(boxstyle = "round,pad=0.5", fc = "#2b2b2b", ec = "gray", lw = 1),
                color = "white",
                fontsize = 10,
                fontweight = "bold",
                ha = "center",
                )
        annot.set_visible(False)




        def hover(event):
            if event.inaxes == ax:
                for i, bar in enumerate(bars):
                    cont, _ = bar.contains(event)
                    if cont:
                        x = bar.get_x() + bar.get_width() / 2
                        y = bar.get_height()
                        annot.xy = (x, y)


                        txt_date = x_labels[i]
                        txt_val = profits[i]
                        annot.set_text(f"{txt_date}\n{txt_val:+.2f}$")


                        annot.get_bbox_patch().set_edgecolor(colors[i])
                        annot.set_visible(True)
                        fig.canvas.draw_idle()
                        return
                if annot.get_visible():
                    annot.set_visible(False)
                    fig.canvas.draw_idle()
        fig.canvas.mpl_connect("motion_notify_event", hover)


        fig.tight_layout()


        self.current_canvas = FigureCanvasTkAgg(fig, master = self.chart_frame)
        self.current_canvas.draw()
        widget = self.current_canvas.get_tk_widget()
        widget.pack(fill = "both", expand = True, padx = 10, pady = (10, 0))



        self.current_toolbar = CustomToolbar(self.current_canvas, self.chart_frame)
        self.current_toolbar.update()
        self.current_toolbar.pack(side = "bottom", fill = "x", padx = 10, pady = 5)
        self.current_toolbar.config(background = '#343638')


        for widget in self.current_toolbar.winfo_children():
            widget.config(background = '#343638')
        self.current_toolbar._message_label.config(background = '#343638', foreground = 'white')







    def draw_drawdown_chart(self):
            self.clear_chart()

            trades = self.app.db.get_all_trades()
            valid_trades = []

            for trade in trades:
                if trade[10] == 1:
                    try:
                        trade_date = datetime.strptime(trade[1], "%d.%m.%Y")
                    except ValueError:
                        try:
                            trade_date = datetime.strptime(trade[1], "%d.%m.%y")
                        except ValueError:
                            continue
                    profit = float(trade[12])
                    valid_trades.append((trade_date, profit))

            valid_trades.sort(key=lambda x: x[0])

            equity = 0.0
            peak = 0.0
            drawdowns = [0.0]

            for _, profit in valid_trades:
                equity += profit
                if equity > peak:
                    peak = equity
                dd = equity - peak
                drawdowns.append(dd)

            x_values = range(len(drawdowns))

            fig, ax = plt.subplots(figsize=(8, 5), dpi=100)
            fig.patch.set_facecolor('#343638')
            ax.set_facecolor('#2b2b2b')

            for spine in ax.spines.values():
                spine.set_color('gray')

            ax.tick_params(colors='white', which='both')
            ax.xaxis.label.set_color('white')
            ax.yaxis.label.set_color('white')
            ax.title.set_color('white')

            line, = ax.plot(x_values, drawdowns, color='#E84A5F', linewidth=2, marker='o', markersize=4)
            ax.fill_between(x_values, drawdowns, 0, color='#E84A5F', alpha=0.3)

            annot = ax.annotate(
                    "", xy=(0,0),
                    xytext=(10,10),
                    textcoords="offset points",
                    bbox = dict(boxstyle="round,pad=0.5", fc="#2b2b2b", ec="#E84A5F", lw=1),
                    color = "white",
                    fontsize = 10,
                    fontweight = "bold",
                    )
            annot.set_visible(False)

            ax.axhline(0, color='gray', linestyle='--', linewidth=1)

            ax.set_title(self.app.get_text("statistic", "drawdown_chart"), pad=15, fontsize=14, fontweight="bold")
            ax.set_xlabel(self.app.get_text("statistic", "number_of_trades"), color="white")
            ax.set_ylabel("Drawdown ($)", color="white")
            ax.grid(True, color='gray', alpha=0.3)

            def hover(event):
                if event.inaxes == ax:
                    cont, ind = line.contains(event)
                    if cont:
                        index = ind["ind"][0]
                        x_data, y_data = line.get_data()
                        px, py = x_data[index], y_data[index]

                        annot.xy = (px, py)
                        xlim = ax.get_xlim()
                        ylim = ax.get_ylim()

                        if px > (xlim[0] + xlim[1]) / 2:
                            x_offset = -15
                            ha = "right"
                        else:
                            x_offset = 15
                            ha = "left"

                        if py > (ylim[0] + ylim[1]) / 2:
                            y_offset = -15
                            va = "top"
                        else:
                            y_offset = 15
                            va = "bottom"

                        annot.set_position((x_offset, y_offset))
                        annot.set_ha(ha)
                        annot.set_va(va)

                        txt_trade = self.app.get_text("statistic", "trade")
                        annot.set_text(f"{txt_trade} {px}\nDD: {py:.2f}$")
                        annot.set_visible(True)
                        fig.canvas.draw_idle()
                    else:
                        if annot.get_visible():
                            annot.set_visible(False)
                            fig.canvas.draw_idle()

            fig.canvas.mpl_connect("motion_notify_event", hover)
            fig.tight_layout()

            self.current_canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
            self.current_canvas.draw()
            widget = self.current_canvas.get_tk_widget()
            widget.pack(fill="both", expand=True, padx=10, pady=(10, 0))

            self.current_toolbar = CustomToolbar(self.current_canvas, self.chart_frame)
            self.current_toolbar.update()
            self.current_toolbar.pack(side="bottom", fill="x", padx=10, pady=5)
            self.current_toolbar.config(background='#343638')

            for widget in self.current_toolbar.winfo_children():
                widget.config(background='#343638')
            self.current_toolbar._message_label.config(background='#343638', foreground='white')










    def draw_rr_scatter(self):
        self.clear_chart()

        trades = self.app.db.get_all_trades()
        rr_values = []
        profit_values = []
        colors = []

        for trade in trades:
            if trade[10] == 1 and trade[9] not in (None, "") and trade[12] not in (None, ""):
                try:
                    rr = float(trade[9])
                    profit = float(trade[12])
                    rr_values.append(rr)
                    profit_values.append(profit)
                    colors.append('#2FA572' if profit >= 0 else '#E84A5F')
                except ValueError:
                    continue

        if not rr_values:
            return

        fig, ax = plt.subplots(figsize=(8, 5), dpi=100)
        fig.patch.set_facecolor('#343638')
        ax.set_facecolor('#2b2b2b')

        for spine in ax.spines.values():
            spine.set_color('gray')

        ax.tick_params(colors='white', which='both')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        
        scatter = ax.scatter(rr_values, profit_values, c=colors, s=60, alpha=0.8, edgecolor='black', linewidth=0.5)

        ax.margins(x=0.1, y=0.1)

        ax.axhline(0, color='gray', linestyle='--', linewidth=1)
        ax.set_title(self.app.get_text("statistic", "rr_profit"), color='white', pad=15, fontsize=14, fontweight="bold")
        ax.set_xlabel(self.app.get_text("statistic", "risk_reward"), color="white")
        ax.set_ylabel(self.app.get_text("statistic", "profit"), color="white")
        ax.grid(True, color='gray', alpha=0.2, linestyle='--')

        annot = ax.annotate(
                "", xy=(0,0), xytext=(10,10), textcoords="offset points",
                bbox=dict(boxstyle="round,pad=0.5", fc="#2b2b2b", ec="gray", lw=1),
                color="white", fontsize=10, fontweight="bold")
        annot.set_visible(False)

        def hover(event):
            if event.inaxes == ax:
                cont, ind = scatter.contains(event)
                if cont:
                    index = ind["ind"][0]
                    px, py = rr_values[index], profit_values[index]
                    annot.xy = (px, py)
                    
                    xlim = ax.get_xlim()
                    ylim = ax.get_ylim()

                    if px > (xlim[0] + xlim[1]) / 2:
                        x_offset = -15
                        ha = "right"
                    else:
                        x_offset = 15
                        ha = "left"

                    if py > (ylim[0] + ylim[1]) / 2:
                        y_offset = -15
                        va = "top"
                    else:
                        y_offset = 15
                        va = "bottom"

                    annot.set_position((x_offset, y_offset))
                    annot.set_ha(ha)
                    annot.set_va(va)
                    
                    annot.set_text(f"RR: {px}\nProfit: {py:+.2f}$")
                    annot.get_bbox_patch().set_edgecolor(colors[index])
                    annot.set_visible(True)
                    fig.canvas.draw_idle()
                else:
                    if annot.get_visible():
                        annot.set_visible(False)
                        fig.canvas.draw_idle()

        fig.canvas.mpl_connect("motion_notify_event", hover)
        fig.tight_layout()

        self.current_canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        self.current_canvas.draw()
        self.current_canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(10, 0))

        self.current_toolbar = CustomToolbar(self.current_canvas, self.chart_frame)
        self.current_toolbar.update()
        self.current_toolbar.pack(side="bottom", fill="x", padx=10, pady=5)
        self.current_toolbar.config(background='#343638')
        for widget in self.current_toolbar.winfo_children():
            widget.config(background='#343638')
        self.current_toolbar._message_label.config(background='#343638', foreground='white')


    def draw_long_short(self):
        self.clear_chart()

        trades = self.app.db.get_all_trades()
        long_profit = 0.0
        short_profit = 0.0

        for trade in trades:
            if trade[10] == 1 and trade[12] not in (None, ""):
                try:
                    p = float(trade[12])
                    if trade[3] == "Long":
                        long_profit += p
                    elif trade[3] == "Short":
                        short_profit += p
                except ValueError:
                    continue

        labels = ['Лонги (Long)', 'Шорти (Short)']
        values = [long_profit, short_profit]
        colors = ['#1f538d', '#e67e22'] 

        fig, ax = plt.subplots(figsize=(8, 5), dpi=100)
        fig.patch.set_facecolor('#343638')
        ax.set_facecolor('#2b2b2b')

        for spine in ax.spines.values():
            spine.set_color('gray')

        ax.tick_params(colors='white', which='both')
        
        bars = ax.bar(labels, values, color=colors, width=0.5)
        ax.margins(y=0.15) 
        ax.axhline(0, color='gray', linestyle='--', linewidth=1)
        
        ax.set_title(self.app.get_text("statistic", "profitable"), color='white', pad=15, fontsize=14, fontweight="bold")
        ax.set_ylabel(self.app.get_text("statistic", "profit_sum"), color="white")
        ax.grid(True, axis='y', color='gray', alpha=0.2, linestyle='--')

        annot = ax.annotate(
                "", xy=(0,0), xytext=(0,10), textcoords="offset points",
                bbox=dict(boxstyle="round,pad=0.5", fc="#2b2b2b", ec="gray", lw=1),
                color="white", fontsize=10, fontweight="bold")
        annot.set_visible(False)

        def hover(event):
            if event.inaxes == ax:
                for i, bar in enumerate(bars):
                    cont, _ = bar.contains(event)
                    if cont:
                        x = bar.get_x() + bar.get_width() / 2
                        y = bar.get_height()
                        y_pos = y if y > 0 else 0 
                        annot.xy = (x, y_pos)
                        
                        xlim = ax.get_xlim()
                        ylim = ax.get_ylim()

                        if x > (xlim[0] + xlim[1]) / 2:
                            x_offset = -15
                            ha = "right"
                        else:
                            x_offset = 15
                            ha = "left"

                        if y_pos > (ylim[0] + ylim[1]) / 2:
                            y_offset = -15
                            va = "top"
                        else:
                            y_offset = 15
                            va = "bottom"

                        annot.set_position((x_offset, y_offset))
                        annot.set_ha(ha)
                        annot.set_va(va)

                        annot.set_text(f"{labels[i]}\n{values[i]:+.2f}$")
                        annot.get_bbox_patch().set_edgecolor(colors[i])
                        annot.set_visible(True)
                        fig.canvas.draw_idle()
                        return
                if annot.get_visible():
                    annot.set_visible(False)
                    fig.canvas.draw_idle()

        fig.canvas.mpl_connect("motion_notify_event", hover)
        fig.tight_layout()

        self.current_canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        self.current_canvas.draw()
        self.current_canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(10, 0))

        self.current_toolbar = CustomToolbar(self.current_canvas, self.chart_frame)
        self.current_toolbar.update()
        self.current_toolbar.pack(side="bottom", fill="x", padx=10, pady=5)
        self.current_toolbar.config(background='#343638')
        for widget in self.current_toolbar.winfo_children():
            widget.config(background='#343638')
        self.current_toolbar._message_label.config(background='#343638', foreground='white')


    def draw_assets_profit(self):
        self.clear_chart()

        trades = self.app.db.get_all_trades()
        asset_profits = {}

        for trade in trades:
            if trade[10] == 1 and trade[12] not in (None, ""):
                try:
                    asset = trade[2]
                    profit = float(trade[12])
                    asset_profits[asset] = asset_profits.get(asset, 0.0) + profit
                except ValueError:
                    continue

        if not asset_profits:
            return

        sorted_assets = sorted(asset_profits.items(), key=lambda x: x[1])
        names = [x[0] for x in sorted_assets]
        profits = [x[1] for x in sorted_assets]
        colors = ['#2FA572' if p >= 0 else '#E84A5F' for p in profits]

        fig, ax = plt.subplots(figsize=(8, 5), dpi=100)
        fig.patch.set_facecolor('#343638')
        ax.set_facecolor('#2b2b2b')

        for spine in ax.spines.values():
            spine.set_color('gray')

        ax.tick_params(colors='white', which='both')
        
        bars = ax.barh(names, profits, color=colors, height=0.6)
        
        ax.margins(x=0.15) 
        
        ax.axvline(0, color='gray', linestyle='--', linewidth=1)
        
        ax.set_title(self.app.get_text("statistic", "profit_sum_assets"), color='white', pad=15, fontsize=14, fontweight="bold")
        ax.set_xlabel("Profit ($)", color="white")
        ax.grid(True, axis='x', color='gray', alpha=0.2, linestyle='--')

        annot = ax.annotate(
                "", xy=(0,0), xytext=(10,0), textcoords="offset points",
                bbox=dict(boxstyle="round,pad=0.5", fc="#2b2b2b", ec="gray", lw=1),
                color="white", fontsize=10, fontweight="bold")
        annot.set_visible(False)

        def hover(event):
            if event.inaxes == ax:
                for i, bar in enumerate(bars):
                    cont, _ = bar.contains(event)
                    if cont:
                        x = bar.get_width()
                        y = bar.get_y() + bar.get_height() / 2
                        annot.xy = (x, y)

                        xlim = ax.get_xlim()
                        ylim = ax.get_ylim()

                        if x > (xlim[0] + xlim[1]) / 2:
                            x_offset = -15
                            ha = "right"
                        else:
                            x_offset = 15
                            ha = "left"

                        if y > (ylim[0] + ylim[1]) / 2:
                            y_offset = -15
                            va = "top"
                        else:
                            y_offset = 15
                            va = "bottom"

                        annot.set_position((x_offset, y_offset))
                        annot.set_ha(ha)
                        annot.set_va(va)
                        
                        annot.set_text(f"{names[i]}\n{profits[i]:+.2f}$")
                        annot.get_bbox_patch().set_edgecolor(colors[i])
                        annot.set_visible(True)
                        fig.canvas.draw_idle()
                        return
                if annot.get_visible():
                    annot.set_visible(False)
                    fig.canvas.draw_idle()

        fig.canvas.mpl_connect("motion_notify_event", hover)
        
        fig.subplots_adjust(left=0.2, right=0.95, top=0.9, bottom=0.15)

        self.current_canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        self.current_canvas.draw()
        self.current_canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(10, 0))

        self.current_toolbar = CustomToolbar(self.current_canvas, self.chart_frame)
        self.current_toolbar.update()
        self.current_toolbar.pack(side="bottom", fill="x", padx=10, pady=5)
        self.current_toolbar.config(background='#343638')
        for widget in self.current_toolbar.winfo_children():
            widget.config(background='#343638')
        self.current_toolbar._message_label.config(background='#343638', foreground='white')










    def draw_day_of_week(self):
            self.clear_chart()

            trades = self.app.db.get_all_trades()
            # 0 = Понеділок, 6 = Неділя
            days_profit = {0: 0.0, 1: 0.0, 2: 0.0, 3: 0.0, 4: 0.0, 5: 0.0, 6: 0.0}
            days_names = [
                    self.app.get_text("statistic", "monday"),
                    self.app.get_text("statistic", "tuesday"),
                    self.app.get_text("statistic", "wednesday"),
                    self.app.get_text("statistic", "thursday"),
                    self.app.get_text("statistic", "friday"),
                    self.app.get_text("statistic", "saturday"),
                    self.app.get_text("statistic", "sunday"),
                    ]

            for trade in trades:
                if trade[10] == 1 and trade[12] not in (None, ""):
                    try:
                        trade_date = datetime.strptime(trade[1], "%d.%m.%Y")
                    except ValueError:
                        try:
                            trade_date = datetime.strptime(trade[1], "%d.%m.%y")
                        except ValueError:
                            continue
                    try:
                        profit = float(trade[12])
                        weekday = trade_date.weekday()
                        days_profit[weekday] += profit
                    except ValueError:
                        continue

            # Беремо робочі дні + вихідні (якщо там були угоди)
            active_indices = [i for i in range(7) if days_profit[i] != 0.0 or i < 5]
            labels = [days_names[i] for i in active_indices]
            values = [days_profit[i] for i in active_indices]
            colors = ['#2FA572' if v >= 0 else '#E84A5F' for v in values]

            fig, ax = plt.subplots(figsize=(8, 5), dpi=100)
            fig.patch.set_facecolor('#343638')
            ax.set_facecolor('#2b2b2b')

            for spine in ax.spines.values():
                spine.set_color('gray')

            ax.tick_params(colors='white', which='both')
            bars = ax.bar(labels, values, color=colors, width=0.5)
            ax.margins(y=0.15)
            ax.axhline(0, color='gray', linestyle='--', linewidth=1)
            
            ax.set_title(self.app.get_text("statistic", "pr_on_day"), color='white', pad=15, fontsize=14, fontweight="bold")
            ax.set_ylabel(self.app.get_text("statistic", "profit_sum"), color="white")
            ax.grid(True, axis='y', color='gray', alpha=0.2, linestyle='--')

            annot = ax.annotate("", xy=(0,0), xytext=(0,10), textcoords="offset points",
                                bbox=dict(boxstyle="round,pad=0.5", fc="#2b2b2b", ec="gray", lw=1),
                                color="white", fontsize=10, fontweight="bold")
            annot.set_visible(False)

            def hover(event):
                if event.inaxes == ax:
                    for i, bar in enumerate(bars):
                        cont, _ = bar.contains(event)
                        if cont:
                            x = bar.get_x() + bar.get_width() / 2
                            y = bar.get_height()
                            y_pos = y if y > 0 else 0 
                            annot.xy = (x, y_pos)
                            
                            xlim, ylim = ax.get_xlim(), ax.get_ylim()
                            x_offset = -15 if x > (xlim[0] + xlim[1]) / 2 else 15
                            ha = "right" if x > (xlim[0] + xlim[1]) / 2 else "left"
                            y_offset = -15 if y_pos > (ylim[0] + ylim[1]) / 2 else 15
                            va = "top" if y_pos > (ylim[0] + ylim[1]) / 2 else "bottom"

                            annot.set_position((x_offset, y_offset))
                            annot.set_ha(ha)
                            annot.set_va(va)
                            annot.set_text(f"{labels[i]}\n{values[i]:+.2f}$")
                            annot.get_bbox_patch().set_edgecolor(colors[i])
                            annot.set_visible(True)
                            fig.canvas.draw_idle()
                            return
                    if annot.get_visible():
                        annot.set_visible(False)
                        fig.canvas.draw_idle()

            fig.canvas.mpl_connect("motion_notify_event", hover)
            fig.tight_layout()

            self.current_canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
            self.current_canvas.draw()
            self.current_canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(10, 0))
            self.current_toolbar = CustomToolbar(self.current_canvas, self.chart_frame)
            self.current_toolbar.update()
            self.current_toolbar.pack(side="bottom", fill="x", padx=10, pady=5)
            self.current_toolbar.config(background='#343638')
            for widget in self.current_toolbar.winfo_children(): widget.config(background='#343638')
            self.current_toolbar._message_label.config(background='#343638', foreground='white')


    def draw_session_profit(self):
        self.clear_chart()

        trades = self.app.db.get_all_trades()
        session_profit = {}

        for trade in trades:
            if trade[10] == 1 and trade[12] not in (None, ""):
                session = trade[4].strip() if trade[4] else "Інше"
                if session == "": session = "Інше"
                try:
                    profit = float(trade[12])
                    session_profit[session] = session_profit.get(session, 0.0) + profit
                except ValueError:
                    continue

        if not session_profit:
            return

        labels = list(session_profit.keys())
        values = list(session_profit.values())
        colors = ['#2FA572' if v >= 0 else '#E84A5F' for v in values]

        fig, ax = plt.subplots(figsize=(8, 5), dpi=100)
        fig.patch.set_facecolor('#343638')
        ax.set_facecolor('#2b2b2b')

        for spine in ax.spines.values():
            spine.set_color('gray')

        ax.tick_params(colors='white', which='both')
        bars = ax.bar(labels, values, color=colors, width=0.5)
        ax.margins(y=0.15)
        ax.axhline(0, color='gray', linestyle='--', linewidth=1)
        
        ax.set_title(self.app.get_text("statistic", "pr_on_session"), color='white', pad=15, fontsize=14, fontweight="bold")
        ax.set_ylabel(self.app.get_text("statistic", "profit_sum"), color="white")
        ax.grid(True, axis='y', color='gray', alpha=0.2, linestyle='--')

        annot = ax.annotate("", xy=(0,0), xytext=(0,10), textcoords="offset points",
                            bbox=dict(boxstyle="round,pad=0.5", fc="#2b2b2b", ec="gray", lw=1),
                            color="white", fontsize=10, fontweight="bold")
        annot.set_visible(False)

        def hover(event):
            if event.inaxes == ax:
                for i, bar in enumerate(bars):
                    cont, _ = bar.contains(event)
                    if cont:
                        x = bar.get_x() + bar.get_width() / 2
                        y = bar.get_height()
                        y_pos = y if y > 0 else 0 
                        annot.xy = (x, y_pos)
                        
                        xlim, ylim = ax.get_xlim(), ax.get_ylim()
                        x_offset = -15 if x > (xlim[0] + xlim[1]) / 2 else 15
                        ha = "right" if x > (xlim[0] + xlim[1]) / 2 else "left"
                        y_offset = -15 if y_pos > (ylim[0] + ylim[1]) / 2 else 15
                        va = "top" if y_pos > (ylim[0] + ylim[1]) / 2 else "bottom"

                        annot.set_position((x_offset, y_offset))
                        annot.set_ha(ha)
                        annot.set_va(va)
                        annot.set_text(f"{labels[i]}\n{values[i]:+.2f}$")
                        annot.get_bbox_patch().set_edgecolor(colors[i])
                        annot.set_visible(True)
                        fig.canvas.draw_idle()
                        return
                if annot.get_visible():
                    annot.set_visible(False)
                    fig.canvas.draw_idle()

        fig.canvas.mpl_connect("motion_notify_event", hover)
        fig.tight_layout()

        self.current_canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        self.current_canvas.draw()
        self.current_canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(10, 0))
        self.current_toolbar = CustomToolbar(self.current_canvas, self.chart_frame)
        self.current_toolbar.update()
        self.current_toolbar.pack(side="bottom", fill="x", padx=10, pady=5)
        self.current_toolbar.config(background='#343638')
        for widget in self.current_toolbar.winfo_children(): widget.config(background='#343638')
        self.current_toolbar._message_label.config(background='#343638', foreground='white')


    def draw_lot_scatter(self):
        self.clear_chart()

        trades = self.app.db.get_all_trades()
        lot_values = []
        profit_values = []
        colors = []

        for trade in trades:
            if trade[10] == 1 and trade[5] not in (None, "") and trade[12] not in (None, ""):
                try:
                    lot = float(trade[5])
                    profit = float(trade[12])
                    lot_values.append(lot)
                    profit_values.append(profit)
                    colors.append('#2FA572' if profit >= 0 else '#E84A5F')
                except ValueError:
                    continue

        if not lot_values:
            return

        fig, ax = plt.subplots(figsize=(8, 5), dpi=100)
        fig.patch.set_facecolor('#343638')
        ax.set_facecolor('#2b2b2b')

        for spine in ax.spines.values():
            spine.set_color('gray')

        ax.tick_params(colors='white', which='both')
        ax.xaxis.label.set_color('white')
        ax.yaxis.label.set_color('white')
        
        scatter = ax.scatter(lot_values, profit_values, c=colors, s=60, alpha=0.8, edgecolor='black', linewidth=0.5)
        ax.margins(x=0.1, y=0.1)
        ax.axhline(0, color='gray', linestyle='--', linewidth=1)
        
        ax.set_title(self.app.get_text("statistic", "lot_vs_pr"), color='white', pad=15, fontsize=14, fontweight="bold")
        ax.set_xlabel(self.app.get_text("statistic", "lots_size"), color="white")
        ax.set_ylabel(self.app.get_text("statistic", "profit"), color="white")
        ax.grid(True, color='gray', alpha=0.2, linestyle='--')

        annot = ax.annotate("", xy=(0,0), xytext=(10,10), textcoords="offset points",
                            bbox=dict(boxstyle="round,pad=0.5", fc="#2b2b2b", ec="gray", lw=1),
                            color="white", fontsize=10, fontweight="bold")
        annot.set_visible(False)

        def hover(event):
            if event.inaxes == ax:
                cont, ind = scatter.contains(event)
                if cont:
                    index = ind["ind"][0]
                    px, py = lot_values[index], profit_values[index]
                    annot.xy = (px, py)
                    
                    xlim, ylim = ax.get_xlim(), ax.get_ylim()
                    x_offset = -15 if px > (xlim[0] + xlim[1]) / 2 else 15
                    ha = "right" if px > (xlim[0] + xlim[1]) / 2 else "left"
                    y_offset = -15 if py > (ylim[0] + ylim[1]) / 2 else 15
                    va = "top" if py > (ylim[0] + ylim[1]) / 2 else "bottom"

                    annot.set_position((x_offset, y_offset))
                    annot.set_ha(ha)
                    annot.set_va(va)
                    
                    annot.set_text(f"Lot: {px}\nProfit: {py:+.2f}$")
                    annot.get_bbox_patch().set_edgecolor(colors[index])
                    annot.set_visible(True)
                    fig.canvas.draw_idle()
                else:
                    if annot.get_visible():
                        annot.set_visible(False)
                        fig.canvas.draw_idle()

        fig.canvas.mpl_connect("motion_notify_event", hover)
        fig.tight_layout()

        self.current_canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        self.current_canvas.draw()
        self.current_canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(10, 0))
        self.current_toolbar = CustomToolbar(self.current_canvas, self.chart_frame)
        self.current_toolbar.update()
        self.current_toolbar.pack(side="bottom", fill="x", padx=10, pady=5)
        self.current_toolbar.config(background='#343638')
        for widget in self.current_toolbar.winfo_children(): widget.config(background='#343638')
        self.current_toolbar._message_label.config(background='#343638', foreground='white')











    def draw_calendar_heatmap(self):
        from datetime import timedelta
        self.clear_chart()

        trades = self.app.db.get_all_trades()
        daily_profit = {}

        for trade in trades:
            if trade[10] == 1 and trade[12] not in (None, ""):
                try:
                    trade_date = datetime.strptime(trade[1], "%d.%m.%Y").date()
                except ValueError:
                    try:
                        trade_date = datetime.strptime(trade[1], "%d.%m.%y").date()
                    except ValueError:
                        continue
                try:
                    profit = float(trade[12])
                    daily_profit[trade_date] = daily_profit.get(trade_date, 0.0) + profit
                except ValueError:
                    continue

        if not daily_profit:
            return

        min_date = min(daily_profit.keys())
        max_date = max(daily_profit.keys())
        
        start_monday = min_date - timedelta(days=min_date.weekday())

        x_weeks = []
        y_days = []
        colors = []
        alphas = []
        profits = []
        dates_str = []

        max_abs_profit = max([abs(v) for v in daily_profit.values()] + [1.0])

        current_date = start_monday
        while current_date <= max_date:
            if current_date in daily_profit:
                profit = daily_profit[current_date]
                week_idx = (current_date - start_monday).days // 7
                day_idx = current_date.weekday() # 0 = Пн, 6 = Нд

                x_weeks.append(week_idx)
                y_days.append(day_idx)
                profits.append(profit)
                dates_str.append(current_date.strftime("%d.%m.%Y"))

                if profit > 0:
                    colors.append('#2FA572')
                elif profit < 0:
                    colors.append('#E84A5F')
                else:
                    colors.append('gray')

                alpha = min(abs(profit) / max_abs_profit, 1.0) * 0.7 + 0.3
                alphas.append(alpha)
            current_date += timedelta(days=1)

        fig, ax = plt.subplots(figsize=(8, 5), dpi=100)
        fig.patch.set_facecolor('#343638')
        ax.set_facecolor('#2b2b2b')

        for spine in ax.spines.values():
            spine.set_color('gray')

        ax.tick_params(colors='white', which='both')
        
        scatter = ax.scatter(x_weeks, y_days, c=colors, s=350, alpha=alphas, marker='s', edgecolor='#2b2b2b', linewidth=1)

        ax.set_yticks(range(7))
        ax.set_yticklabels([
            self.app.get_text("statistic", "monday"),
            self.app.get_text("statistic", "tuesday"),
            self.app.get_text("statistic", "wednesday"),
            self.app.get_text("statistic", "thursday"),
            self.app.get_text("statistic", "friday"),
            self.app.get_text("statistic", "saturday"),
            self.app.get_text("statistic", "sunday"),
            ], color='white')
        ax.invert_yaxis()
        
        ax.set_xticks([])
        ax.set_title(self.app.get_text("statistic", "profit_heatmap"), color='white', pad=15, fontsize=14, fontweight="bold")
        ax.set_xlabel(self.app.get_text("statistic", "distance_in_week"), color="white", labelpad=10)
        
        ax.grid(False) 
        ax.grid(False) 

        ax.margins(x=0.1, y=0.1)

        annot = ax.annotate("", xy=(0,0), xytext=(10,10), textcoords="offset points",
                            bbox=dict(boxstyle="round,pad=0.5", fc="#2b2b2b", ec="gray", lw=1),
                            color="white", fontsize=10, fontweight="bold",
                            annotation_clip=False)
        annot.set_visible(False)

        def hover(event):
            if event.inaxes == ax:
                cont, ind = scatter.contains(event)
                if cont:
                    index = ind["ind"][0]
                    px, py = x_weeks[index], y_days[index]
                    annot.xy = (px, py)
                    
                    xlim = ax.get_xlim()
                    
                    if px > (xlim[0] + xlim[1]) / 2:
                        x_offset = -15
                        ha = "right"
                    else:
                        x_offset = 15
                        ha = "left"

                    if py < 3:
                        y_offset = -15
                        va = "top"
                    else:
                        y_offset = 15
                        va = "bottom"

                    annot.set_position((x_offset, y_offset))
                    annot.set_ha(ha)
                    annot.set_va(va)
                    
                    annot.set_text(f"Дата: {dates_str[index]}\nПрофіт: {profits[index]:+.2f}$")
                    annot.get_bbox_patch().set_edgecolor(colors[index])
                    annot.set_visible(True)
                    fig.canvas.draw_idle()
                else:
                    if annot.get_visible():
                        annot.set_visible(False)
                        fig.canvas.draw_idle()

        fig.canvas.mpl_connect("motion_notify_event", hover)
        
        fig.subplots_adjust(left=0.1, right=0.95, top=0.85, bottom=0.15)

        self.current_canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        self.current_canvas.draw()
        self.current_canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=(10, 0))
        
        self.current_toolbar = CustomToolbar(self.current_canvas, self.chart_frame)
        self.current_toolbar.update()
        self.current_toolbar.pack(side="bottom", fill="x", padx=10, pady=5)
        self.current_toolbar.config(background='#343638')
        for widget in self.current_toolbar.winfo_children(): widget.config(background='#343638')
        self.current_toolbar._message_label.config(background='#343638', foreground='white')
