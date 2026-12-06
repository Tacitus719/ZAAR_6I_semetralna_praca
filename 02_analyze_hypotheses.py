import os
import numpy as np
import pandas as pd
import scipy.stats as stats
import statsmodels.api as sm
import matplotlib.pyplot as plt
import seaborn as sns

# Vytvorenie výstupných priečinkov
os.makedirs("data/processed", exist_ok=True)
os.makedirs("outputs/figures", exist_ok=True)

# 1. NAČÍTANIE A SPOJENIE DÁT
profile = pd.read_csv("data/raw/country_gun_profile.csv")
panel = pd.read_csv("data/raw/firearm_homicides_country_year.csv")

# Z panelových dát vytiahneme najnovší dostupný Gini index a HDP pre každú krajinu
latest_gini = (
    panel.dropna(subset=["gini_index"])
    .sort_values("year")
    .groupby("iso3")["gini_index"]
    .last()
    .rename("gini_latest")
)
latest_gdp = (
    panel.dropna(subset=["gdp_per_capita_usd"])
    .sort_values("year")
    .groupby("iso3")["gdp_per_capita_usd"]
    .last()
    .rename("gdp_latest")
)

df = profile.merge(latest_gini, on="iso3", how="left").merge(latest_gdp, on="iso3", how="left")

# Použijeme 10-ročný priemer vrážd; ak chýba, doplníme najnovší dostupný údaj
df["homicide_rate_clean"] = df["avg_2013_2022_homicide_rate"].fillna(df["latest_homicide_rate"])
df["firearm_homicide_clean"] = df["avg_2013_2022_firearm_homicide_rate"].fillna(df["latest_firearm_homicide_rate"])
df["gdp_clean"] = df["gdp_per_capita_usd_2017"].fillna(df["gdp_latest"])
df["gini_clean"] = df["gini_index_2017"].fillna(df["gini_latest"])

df.to_csv("data/processed/analysis_dataset.csv", index=False)

print("=== 1. DESKRIPTÍVNA ŠTATISTIKA A TEST NORMALITY (SHAPIRO-WILK) ===")
cols = [
    "firearms_per_100_people",
    "homicide_rate_clean",
    "firearm_homicide_clean",
    "avg_2013_2022_firearm_share_of_homicides_pct",
    "gdp_clean",
    "gini_clean",
]
for col in cols:
    s = df[col].dropna()
    stat, p = stats.shapiro(s)
    print(
        f"{col:45s} | N={len(s):3d} | Priemer={s.mean():8.2f} | Medián={s.median():8.2f} | "
        f"Shapiro p={p:.2e} ({'Normálne' if p > 0.05 else 'Nenormálne'})"
    )

print("\n=== 2. TESTOVANIE HYPOTÉZ (hladina významnosti alpha = 0.05) ===")

# H1: Vzťah medzi počtom civilných zbraní a celkovou mierou vrážd (Spearman)
h1_df = df.dropna(subset=["firearms_per_100_people", "homicide_rate_clean"])
rho_h1, p_h1 = stats.spearmanr(h1_df["firearms_per_100_people"], h1_df["homicide_rate_clean"])
print(f"\n[H1] Zbrane vs. Celková miera vrážd (N={len(h1_df)}):")
print(f"     Spearman rho = {rho_h1:.4f}, p-hodnota = {p_h1:.4e}")

# H2: Vzťah medzi počtom civilných zbraní a podielom vrážd strelnou zbraňou (Spearman)
h2_df = df.dropna(subset=["firearms_per_100_people", "avg_2013_2022_firearm_share_of_homicides_pct"])
rho_h2, p_h2 = stats.spearmanr(
    h2_df["firearms_per_100_people"], h2_df["avg_2013_2022_firearm_share_of_homicides_pct"]
)
print(f"\n[H2] Zbrane vs. Podiel vrážd strelnou zbraňou v % (N={len(h2_df)}):")
print(f"     Spearman rho = {rho_h2:.4f}, p-hodnota = {p_h2:.4e}")

# H3: Porovnanie horného kvartilu (top 25% ozbrojených) vs. dolného kvartilu (bottom 25%) - Mann-Whitney U
q25 = h1_df["firearms_per_100_people"].quantile(0.25)
q75 = h1_df["firearms_per_100_people"].quantile(0.75)
low_guns = h1_df[h1_df["firearms_per_100_people"] <= q25]["homicide_rate_clean"]
high_guns = h1_df[h1_df["firearms_per_100_people"] >= q75]["homicide_rate_clean"]
u_h3, p_h3 = stats.mannwhitneyu(high_guns, low_guns, alternative="two-sided")
print(f"\n[H3] Horný kvartil zbraní (>={q75:.1f}, N={len(high_guns)}) vs. Dolný kvartil (<={q25:.1f}, N={len(low_guns)}):")
print(f"     Medián vrážd (Vysoké zbrane) = {high_guns.median():.2f} | Medián vrážd (Nízke zbrane) = {low_guns.median():.2f}")
print(f"     Mann-Whitney U = {u_h3:.1f}, p-hodnota = {p_h3:.4e}")

# H4: Viacnásobná lineárna regresia (štandardizované beta koeficienty: Zbrane + Gini + log(HDP))
h4_df = df.dropna(subset=["firearms_per_100_people", "homicide_rate_clean", "gini_clean", "gdp_clean"]).copy()
h4_df["log_homicide"] = np.log1p(h4_df["homicide_rate_clean"])
h4_df["log_gdp"] = np.log(h4_df["gdp_clean"])

# Z-štandardizácia pre priame porovnanie sily prediktorov (Beta koeficienty)
X_cols = ["firearms_per_100_people", "gini_clean", "log_gdp"]
X_std = (h4_df[X_cols] - h4_df[X_cols].mean()) / h4_df[X_cols].std()
X_std = sm.add_constant(X_std)
y_std = (h4_df["log_homicide"] - h4_df["log_homicide"].mean()) / h4_df["log_homicide"].std()

model = sm.OLS(y_std, X_std).fit()
print(f"\n[H4] Viacnásobná regresia (N={len(h4_df)}, R2 = {model.rsquared:.3f}, Adj. R2 = {model.rsquared_adj:.3f}):")
for var in X_cols:
    print(f"     {var:25s} | Beta = {model.params[var]:+.4f} | p-hodnota = {model.pvalues[var]:.4e}")

# H5: Len vyspelé krajiny (High income) - korelácia zbraní a vrážd
h5_df = h1_df[h1_df["income_group"] == "High income"]
rho_h5, p_h5 = stats.spearmanr(h5_df["firearms_per_100_people"], h5_df["homicide_rate_clean"])
print(f"\n[H5] Iba krajiny s vysokým príjmom - High income (N={len(h5_df)}):")
print(f"     Spearman rho = {rho_h5:.4f}, p-hodnota = {p_h5:.4e}")

# 3. GENEROVANIE GRAFOV DO PREZENTÁCIE
sns.set_theme(style="whitegrid")

# --- Graf 1: Scatter plot Zbrane vs. Vraždy s vyznačením SVK a USA ---
plt.figure(figsize=(11, 6))
ax = sns.scatterplot(
    data=h1_df,
    x="firearms_per_100_people",
    y="homicide_rate_clean",
    hue="income_group",
    alpha=0.75,
    s=70,
)

# Zvýraznenie SVK a USA
highlight_iso = ["SVK", "USA", "CHE", "JPN"]
hl_df = h1_df[h1_df["iso3"].isin(highlight_iso)]
plt.scatter(
    hl_df["firearms_per_100_people"],
    hl_df["homicide_rate_clean"],
    s=130,
    facecolors="none",
    edgecolors="black",
    linewidths=2.0,
    zorder=5,
)

offsets = {"SVK": (18, -18), "USA": (-38, 18)}
for _, row in hl_df.iterrows():
    iso = row["iso3"]
    ax.annotate(
        f"{iso} ({row['firearms_per_100_people']:.1f}; {row['homicide_rate_clean']:.1f})",
        xy=(row["firearms_per_100_people"], row["homicide_rate_clean"]),
        xytext=offsets.get(iso, (15, 15)),
        textcoords="offset points",
        fontsize=9,
        fontweight="bold",
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="black", alpha=0.9),
        arrowprops=dict(arrowstyle="->", color="black", lw=1.2),
        zorder=6,
    )

plt.xscale("symlog")
plt.yscale("symlog")
plt.xlim(left=0, right=200)
plt.ylim(bottom=0, top=100)
plt.title(f"Civilné zbrane vs. Miera úmyselných vrážd (N={len(h1_df)}, Spearman ρ={rho_h1:.2f})")
plt.xlabel("Počet civilných zbraní na 100 obyvateľov (log mierka)")
plt.ylabel("Miera úmyselných vrážd na 100 000 obyvateľov (log mierka)")
plt.legend(title="Príjmová skupina", bbox_to_anchor=(1.02, 1), loc="upper left", borderaxespad=0)
plt.tight_layout()
plt.savefig("outputs/figures/01_zbrane_vs_vrazdy.png", dpi=300, bbox_inches="tight")
plt.close()

# --- Graf 2: Boxplot H3 s označením min a max kódom krajiny ---
low_df = h1_df[h1_df["firearms_per_100_people"] <= q25].copy()
high_df = h1_df[h1_df["firearms_per_100_people"] >= q75].copy()

label_low = f"Dolný kvartil\n(≤ {q25:.1f} zbraní/100 ob.)"
label_high = f"Horný kvartil\n(≥ {q75:.1f} zbraní/100 ob.)"

low_df["Skupina"] = label_low
high_df["Skupina"] = label_high
h3_plot_df = pd.concat([low_df, high_df], ignore_index=True)

plt.figure(figsize=(8.5, 5.5))
ax2 = sns.boxplot(
    data=h3_plot_df,
    x="Skupina",
    y="homicide_rate_clean",
    hue="Skupina",
    showfliers=False,
    palette="Set2",
    legend=False,
)
sns.stripplot(
    data=h3_plot_df,
    x="Skupina",
    y="homicide_rate_clean",
    color="black",
    alpha=0.4,
    size=4,
    jitter=0.12,
    ax=ax2,
)

# Označenie 1x min a 1x max (iso3) pre každý kvartil
for x_pos, sub_df in [(0, low_df), (1, high_df)]:
    row_max = sub_df.loc[sub_df["homicide_rate_clean"].idxmax()]
    row_min = sub_df.loc[sub_df["homicide_rate_clean"].idxmin()]

    ax2.annotate(
        f"max: {row_max['iso3']} ({row_max['homicide_rate_clean']:.1f})",
        xy=(x_pos, row_max["homicide_rate_clean"]),
        xytext=(18, 0),
        textcoords="offset points",
        va="center",
        fontsize=8.5,
        fontweight="bold",
        color="#b22222",
        arrowprops=dict(arrowstyle="->", color="#b22222", lw=0.9),
    )
    ax2.annotate(
        f"min: {row_min['iso3']} ({row_min['homicide_rate_clean']:.2f})",
        xy=(x_pos, row_min["homicide_rate_clean"]),
        xytext=(24, -10),
        textcoords="offset points",
        va="center",
        fontsize=8.5,
        fontweight="bold",
        color="#2e7d32",
        arrowprops=dict(arrowstyle="->", color="#2e7d32", lw=0.9),
    )

plt.ylim(bottom=-3)
plt.title(f"Porovnanie miery vrážd: najmenej vs. najviac ozbrojené krajiny (p={p_h3:.3f})")
plt.ylabel("Miera úmyselných vrážd na 100 000 obyvateľov")
plt.xlabel("Skupina")
plt.tight_layout()
plt.savefig("outputs/figures/02_kvartily_boxplot.png", dpi=300)
plt.close()

# --- Graf 3: Sila prediktorov v regresnom modeli (H4) ---
betas = model.params[X_cols]
plt.figure(figsize=(8, 4.5))
colors = ["#d9534f" if b > 0 else "#5cb85c" for b in betas]
labels = ["Zbrane / 100 obyv.", "Gini index (nerovnosť)", "log(HDP na obyv.)"]
plt.barh(labels, betas.values, color=colors)
plt.axvline(0, color="black", linewidth=0.8)
plt.title(f"Štandardizované Beta koeficienty v regresnom modeli (R² = {model.rsquared:.2f})")
plt.xlabel("Štandardizovaný vplyv (Beta) na mieru vrážd")
plt.tight_layout()
plt.savefig("outputs/figures/03_regresia_beta.png", dpi=300)
plt.close()

print("\nHotovo! Upravené grafy boli uložené do outputs/figures/.")
