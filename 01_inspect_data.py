import glob
import pandas as pd

files = sorted(glob.glob("data/raw/*.csv"))
print(f"Nájdené CSV súbory ({len(files)}):")

for f in files:
    df = pd.read_csv(f)
    print("\n" + "=" * 60)
    print(f"Súbor: {f} | Rozmery: {df.shape[0]} riadkov x {df.shape[1]} stĺpcov")
    print("Stĺpce:", list(df.columns))
    print("\nPočet nenulových hodnôt v kľúčových stĺpcoch:")
    print(df.notnull().sum().to_string())
