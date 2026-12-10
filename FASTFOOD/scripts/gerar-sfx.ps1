# Gera efeitos sonoros originais (sintetizados) para o anuncio: whoosh e pop.
$out = Join-Path $PSScriptRoot '..\audio\sfx'
New-Item -ItemType Directory -Force $out | Out-Null
Add-Type -TypeDefinition @'
using System; using System.IO;
public static class Sfx {
  const int R = 48000;
  static void Save(string path, double[] s) {
    using (var w = new BinaryWriter(File.Create(path))) {
      int n = s.Length;
      w.Write("RIFF".ToCharArray()); w.Write(36 + n * 2); w.Write("WAVE".ToCharArray());
      w.Write("fmt ".ToCharArray()); w.Write(16); w.Write((short)1); w.Write((short)1);
      w.Write(R); w.Write(R * 2); w.Write((short)2); w.Write((short)16);
      w.Write("data".ToCharArray()); w.Write(n * 2);
      foreach (var v in s) w.Write((short)Math.Max(-32767, Math.Min(32767, v * 32767)));
    }
  }
  public static void Whoosh(string path) {
    var rnd = new Random(7); int n = (int)(R * 0.45); var s = new double[n];
    double lp = 0, lp2 = 0;
    for (int i = 0; i < n; i++) {
      double t = (double)i / n;
      double env = Math.Sin(Math.PI * Math.Pow(t, 0.7));
      double cut = 0.02 + 0.25 * Math.Sin(Math.PI * t);
      double x = rnd.NextDouble() * 2 - 1;
      lp += cut * (x - lp); lp2 += cut * (lp - lp2);
      s[i] = lp2 * env * 2.2;
    }
    Save(path, s);
  }
  public static void Pop(string path) {
    int n = (int)(R * 0.14); var s = new double[n]; double ph = 0;
    for (int i = 0; i < n; i++) {
      double t = (double)i / R;
      double f = 900 * Math.Exp(-t * 18) + 380;
      ph += 2 * Math.PI * f / R;
      s[i] = Math.Sin(ph) * Math.Exp(-t * 30) * 0.7;
    }
    Save(path, s);
  }
}
'@
[Sfx]::Whoosh((Join-Path $out 'whoosh.wav'))
[Sfx]::Pop((Join-Path $out 'pop.wav'))
Get-ChildItem $out | ForEach-Object { "ok $($_.FullName)" }
