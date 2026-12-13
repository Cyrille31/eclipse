import sys
p=sys.argv[1]; s=open(p,encoding='utf-8').read()
def rep(a,b,n=1):
    global s
    c=s.count(a); assert c==n,(a[:70],c); s=s.replace(a,b)
# ---------- JS ----------
rep("const YMIN=1000, YMAX=3000;","const YMIN=-999, YMAX=3000;           // de 1000 av. J.-C. a l'an 3000")
rep("  const [y,m,d]=e.d.split('-').map(Number);\n  return {d:e.d,",
    "  const [y,m,d]=ymd(e.d);\n  return {d:e.d,")
rep("const ECL=RAW.map(e=>{",
"""/* Dates : annee astronomique (0 = 1 av. J.-C., -999 = 1000 av. J.-C.), calendrier
   julien avant le 15 octobre 1582. */
function ymd(s){ const m=/^(-?\\d+)-(\\d+)-(\\d+)$/.exec(s); return [+m[1],+m[2],+m[3]]; }
const ECL=RAW.map(e=>{""")
rep("const fdate=(d,m,y)=>EN()?MONTHS[m-1]+' '+d+', '+y:d+' '+MOIS[m-1]+' '+y;",
"""/* Annee historique : pas d'annee zero, l'annee astronomique 0 est 1 av. J.-C. */
const fyear=(y,court)=>y>0?String(y):(1-y)+(EN()?' BC':court?' av.':' av. J.-C.');
const fdate=(d,m,y)=>EN()?MONTHS[m-1]+' '+d+', '+fyear(y):d+' '+MOIS[m-1]+' '+fyear(y);
function frange(a,b){
  if(a>0) return a+'–'+b;
  if(b<=0) return (1-a)+'–'+fyear(b);
  return fyear(a)+' – '+b;
}
/* Incertitude sur ΔT (Morrison et Stephenson) : environ 0,8 u² s, u en siecles
   depuis 1820 ; convertie en degres de longitude (15° par heure). */
const sigLon=y=>0.8*Math.pow((y-1820)/100,2)*15/3600;""")
rep("  $('fW').textContent=Math.floor(co)+'–'+Math.floor(co+cs);",
    "  $('fW').textContent=frange(Math.floor(co),Math.floor(co+cs));")
rep("  const e=ECL[i], [y,m,d]=e.d.split('-').map(Number);","  const e=ECL[i], [y,m,d]=ymd(e.d);")
# graduations du peigne en annees historiques
rep("  const step=cs>1100?200:cs>550?100:","  const step=cs>2200?500:cs>1100?200:cs>550?100:")
rep("""  for(let y=Math.ceil(co/step)*step;y<=co+cs;y+=step){
    const x=cxOf(y);""","""  /* reperes ronds en annees historiques : avant notre ere, l'annee « N av. J.-C. »
     se place a l'annee astronomique 1-N ; il n'y a pas d'annee zero. */
  const reperes=[];
  for(let n=Math.floor((1-co)/step)*step;n>=step;n-=step){ const y=1-n; if(y>=co&&y<=co+cs) reperes.push([y,fyear(y,true)]); }
  for(let y=Math.max(step,Math.ceil(co/step)*step);y<=co+cs;y+=step) reperes.push([y,String(y)]);
  for(const [y,lab] of reperes){
    const x=cxOf(y);""")
rep("    t.textContent=y; labelsG.appendChild(t);","    t.textContent=lab; labelsG.appendChild(t);")
rep("""  $('popN').textContent=EN()?'At the point touched, at the moment of local maximum.':'Au point touché, à l\\'instant du maximum local.';""",
"""  let note=EN()?'At the point touched, at the moment of local maximum.':'Au point touché, à l\\'instant du maximum local.';
  if(c.y<1000){ const sl=sigLon(c.y);
    note+=EN()?' Position uncertain by about ±'+sl.toFixed(1)+'° in longitude (ΔT).'
             :' Position incertaine d\\'environ ±'+sl.toFixed(1).replace('.',',')+'° en longitude (ΔT).'; }
  $('popN').textContent=note;""")
rep("title:{fr:document.title,en:'On the trail of eclipses · 1000–3000'}","title:{fr:document.title,en:'On the trail of eclipses · 1000 BC – 3000'}")
# ---------- HTML / textes ----------
N=sys.argv[2]; NFMT=N[:-3]+' '+N[-3:] if len(N)>3 else N; NEN=N[:-3]+','+N[-3:] if len(N)>3 else N
rep("<title>Sur la trace des éclipses · 1000–3000</title>","<title>Sur la trace des éclipses · 1000 av. J.-C. – 3000</title>")
rep("""content="Atlas interactif des bandes de totalité des éclipses solaires, de l'an 1000 à l'an 3000.">""",
    """content="Atlas interactif des bandes de totalité des éclipses solaires, de 1000 av. J.-C. à l'an 3000.">""")
rep("""aria-label="Les 1485 éclipses totales de l'an 1000 à l'an 3000, par date et durée" data-en-aria="The 1485 total eclipses from the year 1000 to 3000, by date and duration\"""",
    """aria-label="Les %s éclipses totales de 1000 av. J.-C. à l'an 3000, par date et durée" data-en-aria="The %s total eclipses from 1000 BC to the year 3000, by date and duration\""""%(NFMT,NEN))
rep("Toutes les bandes de totalité qui balaient la Terre entre l'an 1000 et l'an 3000,","Toutes les bandes de totalité qui balaient la Terre entre l'an 1000 av. J.-C. et l'an 3000,")
rep("Every path of totality that sweeps across the Earth between the years 1000 and 3000,","Every path of totality that sweeps across the Earth between 1000 BC and the year 3000,")
rep("glissé pour parcourir les mille ans passés et les mille ans à venir.","glissé pour parcourir trois millénaires de passé et un millénaire à venir.")
rep("drag to travel through the thousand years past and the thousand years to come.","drag to travel through three thousand years of past and a thousand years to come.")
rep("déplie les deux millénaires.","déplie les quatre millénaires.")
rep("unfolds both millennia.","unfolds all four millennia.")
rep("à quelques dizaines de secondes jusqu'en l'an 1000, grâce notamment aux récits d'éclipses antiques.",
    "à quelques dizaines de secondes jusqu'en l'an 1000, à quelques minutes au-delà, grâce notamment aux récits d'éclipses antiques.")
rep("to a few tens of seconds back to the year 1000, thanks in particular to accounts of ancient eclipses.",
    "to a few tens of seconds back to the year 1000, to a few minutes beyond, thanks in particular to accounts of ancient eclipses.")
rep("""C'est cette incertitude, et non le calcul, qui interdit d'aller beaucoup plus loin — vers −3000 elle atteint plusieurs degrés de rotation terrestre, soit un changement de continent.</p>""",
"""<strong>Avant l'an 1000, elle grandit vite</strong> : environ ±4 minutes vers l'an 0 et ±10 minutes vers 1000 av. J.-C., soit ±1° puis ±2,7° de longitude — une centaine, puis environ 250 kilomètres. La date, la durée et la latitude de la bande restent sûres ; sa position est-ouest doit se lire comme indicative, et la fiche du point en rappelle l'ordre de grandeur. C'est cette incertitude, et non le calcul, qui interdit d'aller beaucoup plus loin — vers −3000 elle atteint plusieurs degrés de plus, soit un changement de pays.</p>
    <p class="fine">Avant l'an 1000, les positions du Soleil et de la Lune viennent de l'éphéméride JPL DE406, la même que le Canon des éclipses de cinq millénaires d'Espenak et Meeus, avec le ΔT de Morrison et Stephenson corrigé de l'accélération séculaire de la Lune propre à DE406, comme dans ce canon. Les éclipses du XIe siècle recalculées par cette voie retombent à une vingtaine de kilomètres de celles de l'atlas, bien en deçà de l'incertitude de l'époque.</p>""")
rep("""It is this uncertainty, not the calculation, that rules out going much further — towards −3000 it reaches several degrees of Earth rotation, which means a change of continent.</p>""",
"""<strong>Before the year 1000 it grows fast</strong>: about ±4 minutes around year 0 and ±10 minutes around 1000 BC, that is ±1° then ±2.7° of longitude — about a hundred, then about 250 kilometres. The date, duration and latitude of the path remain sound; its east–west position should be read as indicative, and the point card recalls its order of magnitude. It is this uncertainty, not the calculation, that rules out going much further — towards −3000 it grows by several degrees more, which means a change of country.</p>
    <p class="fine">Before the year 1000, the positions of the Sun and Moon come from the JPL DE406 ephemeris, the same as Espenak and Meeus's Five Millennium Canon of Solar Eclipses, with Morrison and Stephenson's ΔT corrected for the Moon's secular acceleration specific to DE406, as in that canon. Eclipses of the 11th century recomputed this way fall within about twenty kilometres of those of the atlas, well below the uncertainty of the period.</p>""")
rep("Il subsiste neuf éclipses, toutes hors du siècle courant, dont","Il subsiste quelques éclipses, toutes hors du siècle courant, dont")
rep("Nine eclipses remain, all outside the current century, whose","A few eclipses remain, all outside the current century, whose")
rep("version 3.0","version 3.1",3); rep("Version 3.0","Version 3.1",2)
open(p,'w',encoding='utf-8').write(s); print('patch ok')
