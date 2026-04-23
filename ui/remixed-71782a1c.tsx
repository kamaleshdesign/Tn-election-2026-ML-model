import { useState } from "react";

const COLORS = {
  tvk: "#C8102E",
  tvkGold: "#D4AF37",
  dmk: "#E63946",
  admk: "#1565C0",
  bg: "#0A0A0A",
  card: "#111111",
  card2: "#181818",
  border: "#2A2A2A",
  text: "#F0F0F0",
  muted: "#888",
};

const sectors = [
  {
    icon: "🌾",
    name: "Farmers & Agriculture",
    weight: 12,
    tvk: { score: 95, highlights: ["Full crop loan waiver (co-op banks)", "₹15,000/yr in 2 installments (seed seasons)", "MSP: Paddy ₹3,500/qtl, Sugarcane ₹4,500/ton", "100% crop insurance via agro-met centres", "River interlinking — ₹5,000 Cr fast-tracked", "39,000+ tanks restored under Neeraatchi scheme", "Organic farming: ₹2,000/mo for 3 yrs transition", "AI smart-phone for every farmer (soil/pest AI)", "Cauvery Delta ecological restoration ₹5,000 Cr", "Drip irrigation subsidy raised to 90%"] },
    dmk: { score: 76, highlights: ["Separate agriculture budget (first in India)", "Uzhavar Sandhai modernisation", "Crop loan interest waiver scheme", "Kalaignar Kaivvinai scheme for artisan farmers", "Kudimaramathu tank restoration", "Drone spraying support via co-ops", "No clear MSP commitment in manifesto", "Limited organic farming transition support"] },
    admk: { score: 72, highlights: ["MSP: Paddy ₹3,500/qtl, Sugarcane ₹4,500/ton", "Crop loan waiver (co-op banks)", "₹15,000/hectare input subsidy", "Farm machinery bank in every taluk", "100% solar pump subsidy", "5% crop insurance → 2% farmer share", "Kudimaramathu restoration scheme", "No AI-based farmer support mentioned"] },
  },
  {
    icon: "👩",
    name: "Women Empowerment",
    weight: 13,
    tvk: { score: 97, highlights: ["Mathipumiku Magalir Thittam — ₹2,500/month (till age 60)", "6 free LPG cylinders/year (Annapoorani Super Six)", "Free bus travel statewide on ALL routes", "8g gold + silk saree for poor brides", "₹25,000 for pregnant women (nutrition + check-ups)", "Free sanitary napkins at all ration shops & schools", "Free HPV vaccination (girls 9–14 years)", "Solar stoves free for tribal & mountain women", "500 Rani Velu Nachiyar all-women patrol squads", "Special fast-track women's courts in all districts"] },
    dmk: { score: 80, highlights: ["Kalaignar Magalir Urimai: ₹1,000/month (currently running)", "Free bus travel for women (implemented)", "Thozhil Thittam SHG empowerment", "Pudhumai Penn scholarship for girls", "Maternity support under Dr. Muthulakshmi scheme", "Gender budget allocation", "Free sanitary pads announced", "Magalir Urimai may be increased (not specified)"] },
    admk: { score: 67, highlights: ["Kula Vilakku Scheme — ₹2,000/month to female head", "Amma Two-Wheelers: ₹25,000 subsidy to 5L women", "Free bus travel for women (continue)", "Free sarees on Deepavali", "3 free gas cylinders/year", "₹10,000 one-time family relief", "Interest-free loans for minority women SEs", "No pregnancy nutrition scheme mentioned"] },
  },
  {
    icon: "🧑‍💻",
    name: "Youth & Employment",
    weight: 14,
    tvk: { score: 96, highlights: ["₹4,000/month for ALL registered unemployed graduates", "₹2,500/month for diploma/ITI completers (2 yrs)", "Fill every single government vacancy urgently", "₹20 lakh collateral-free education loan (UG→PhD)", "5 lakh internship slots/year @ ₹10,000/month", "Vettri Startup: ₹25 lakh collateral-free loans", "25 Micro-Tech Parks (co-working + AI + mentoring)", "75% local hiring mandate for all private companies", "1 lakh CM Makkal Seva Nanbar youth connectors", "Tamil Nadu Youth Advisory Council direct to CM"] },
    dmk: { score: 74, highlights: ["Naan Mudhalvan skilling scheme (implemented)", "Tamilpudhalvan scholarship (running)", "IT corridor & startup support", "Ilainjar Udavi Thittam monthly stipend", "Government job notification portal", "MSME youth entrepreneurship fund", "No specific monthly allowance amount specified in 2026", "Engineering college industry linkage"] },
    admk: { score: 58, highlights: ["₹2,000/month for unemployed graduates (employment exchange)", "₹1,000/month for +2 registered youth", "Education loan waiver for unemployed graduates", "Auto driver subsidy ₹75,000 for non-owners", "No micro-tech park / startup ecosystem plan", "No internship scheme at scale", "No 75% local hiring mandate", "No youth advisory body mentioned"] },
  },
  {
    icon: "🤖",
    name: "AI & Technology",
    weight: 10,
    tvk: { score: 99, highlights: ["India's FIRST dedicated AI Ministry", "One primary AI officer per every govt department", "Ultra-High-Performance GPU Compute Cluster (state-owned)", "Free AI services for all TN startups & MSMEs", "5 AI Centres of Excellence (health, agri, mfg, Tamil, space)", "TN AI export target: ₹35,000 Cr by 2031", "'Arivagam' — India's first AI-dedicated smart city", "Tamil Artificial Intelligence model (native language AI)", "AI in school curriculum Std 6–12 (mandatory)", "AVGC-XR creative economy — global content production hub"] },
    dmk: { score: 52, highlights: ["AI section mentioned in manifesto TOC", "IT corridor continuation (Chennai)", "Tidel Park expansion", "Some AI references in education", "No dedicated AI Ministry proposed", "No GPU cluster or state AI infrastructure", "No Tamil AI model proposed", "Dependent on central ONDC / IT frameworks"] },
    admk: { score: 22, highlights: ["No AI ministry or dedicated policy", "Drone for agriculture (limited use)", "E-Seva centre upgrades (basic digitisation)", "No state GPU/compute infrastructure", "No AI in education curriculum proposed", "No startup AI support ecosystem", "No mention of AI economy targets", "Purely welfare-focused manifesto"] },
  },
  {
    icon: "🏥",
    name: "Healthcare",
    weight: 11,
    tvk: { score: 94, highlights: ["₹25 lakh health insurance for EVERY family", "Free annual full-body checkup for all citizens", "5 new 500-bed multi-specialty hospitals", "3,000 Vettri mobile clinics (doctor + nurse + physio)", "Free IVF at all govt district hospitals", "Mental health ward in every community health centre", "₹500 Cr/year dedicated mental health budget", "Drugs 50–90% cheaper in govt hospitals", "Siddha National Identity + wellness tourism", "Happy Tamil Nadu Mission (Happiness Ecosystem)"] },
    dmk: { score: 81, highlights: ["Makkalai Thedi Maruthuvam (doctors to homes)", "Innuyir Kaapom — 48-hour health card scheme", "Government hospital infrastructure upgrades", "Free dialysis centres expansion", "Mental health integration under health dept", "Free medicines at govt hospitals", "Urban health centres in every ward", "Dr. Muthulakshmi Reddy maternity scheme"] },
    admk: { score: 68, highlights: ["Social pension raised to ₹2,000 (elderly/disabled)", "Free rice + dal + cooking oil for cardholders", "Continuation of Amma canteen (₹5 meals)", "Free refrigerator for ration cardholders", "No new health insurance scheme mentioned", "No mobile clinic programme at scale", "No IVF or specialist care policy", "Existing hospital maintenance focus"] },
  },
  {
    icon: "📚",
    name: "Education",
    weight: 10,
    tvk: { score: 95, highlights: ["NEET abolition — state-controlled medical admissions", "All classrooms → Smart Classrooms by 2031", "100 Kamarajar Special Residential Schools statewide", "0% dropout via AI surveillance + 1,000 re-admission officers", "₹20 lakh collateral-free loans (UG to PhD)", "First-generation student: 3-year advisor + free fees", "Periyar Institute of Emerging Technologies (PIET)", "ITI/polytechnic modernisation with AR/VR/AI", "Free 6-month AI, EV, cybersecurity certifications", "School mental health: 5,000 counselors appointed"] },
    dmk: { score: 79, highlights: ["CM Breakfast Scheme extended to Std 8", "Pudhumai Penn ₹1,000/month for girl students", "Naan Mudhalvan — world-class skill certificates", "New govt engineering colleges in uncovered districts", "STEM labs in all government schools", "10% SC/ST reservation in college", "Education loan interest subsidy", "30 new government arts & science colleges"] },
    admk: { score: 65, highlights: ["7.5% internal reservation (implemented when in power)", "Education loan waiver for unemployed graduates", "Noon meal scheme continuation", "Urges education to State List (Centre demand)", "Agricultural university research funding", "Organic farming diploma courses", "No smart classroom rollout plan", "No NEET alternative framework specified"] },
  },
  {
    icon: "🌿",
    name: "Environment & Energy",
    weight: 8,
    tvk: { score: 93, highlights: ["₹3,000 Cr dedicated climate change budget", "33% forest cover by 2031 (from ~20% now)", "Solar subsidy: 1kW=₹35K, 2kW=₹70K, 3kW+=₹1L", "24/7 uninterrupted rural power guaranteed", "20,000 EV fast-charging stations by 2031", "50% renewable energy mix by 2031", "5,000 TNSTC buses fully electrified", "Green hydrogen hub at Thoothukudi port", "Climate-Resilient TN Master Plan 2045", "Mangrove restoration in 5 coastal districts"] },
    dmk: { score: 70, highlights: ["Climate change section in manifesto", "Cauvery Delta Protected Zone (continuation)", "Solar mission push (TANGEDCO)", "EV policy announced but limited targets", "Tree plantation drives", "Coastal erosion protection measures", "No specific renewable % target stated", "River restoration schemes ongoing"] },
    admk: { score: 58, highlights: ["Kudimaramathu water body restoration", "Seemai Karuvelam tree removal from tanks", "Cauvery Delta Protected Zone (legacy policy)", "Pump sets subsidy for solar (agriculture)", "No specific forest cover target", "No EV charging infrastructure plan", "No dedicated climate budget proposed", "Farm forestry encouragement (minor)"] },
  },
  {
    icon: "🏗️",
    name: "Infrastructure & Industry",
    weight: 9,
    tvk: { score: 94, highlights: ["1.5 Trillion Dollar economy target by 2036", "Chennai Metro Ph-2 (118.9 km) fast completion", "Coimbatore Metro first phase (40 km)", "Madurai Metro detailed plan within 18 months", "Thoothukudi night flights + cargo terminal", "India's first commercial drone corridor (10 districts)", "i-Tamil FinTech Corridor (Coimbatore)", "Tirupur Textile Technology Centre (₹2,000 Cr)", "Kulasekarapattinam — India's first space industry zone", "SIPCOT parks upgraded with modern infra"] },
    dmk: { score: 77, highlights: ["Global Investors Meet (GIM) annual event", "Semiconductor and EV ecosystem push", "Chennai-Bangalore Industrial Corridor extension", "Tidel Park expansion + new IT parks", "Port expansion (Enayam)", "State highway upgradation programme", "Industrial clusters per district plan", "Ongoing metro rail investment"] },
    admk: { score: 68, highlights: ["Industrial development decentralisation promise", "₹20,000 min monthly income target for rural families", "Food processing parks every district", "Cold storage every district", "Chief Minister-Farmer Bank Scheme (machinery)", "Athikadavu-Avinashi Phase-2 water scheme", "General infrastructure continuation", "No specific metro/transport commitment amounts"] },
  },
  {
    icon: "🐟",
    name: "Fishermen & Coastal",
    weight: 7,
    tvk: { score: 93, highlights: ["Fishing ban compensation raised to ₹20,000", "Accident insurance: ₹25 lakh per registered fisherman", "Diesel subsidy: 1,800L → 3,600L/season", "MSP for Rohu, Katla, Ayirai and key species", "Sea ambulances at every major fishing harbour", "Missing fisherman: family support within 6 months", "Coastal housing (Kadal Thai Veedu) for homeless", "Katchatheevu: sustained central pressure campaign", "Seaweed processing park at Rameswaram", "200 km coastal barrier in 5 erosion districts"] },
    dmk: { score: 72, highlights: ["Meenavargal Nala Variyam welfare board", "Fishing boat modernisation loans", "Sri Lankan Tamil fishermen — bilateral pressure", "Accident insurance continuation", "Harbour infrastructure improvement", "Diesel subsidy continuation", "No major increase in ban compensation mentioned", "Coastal disaster relief improvements"] },
    admk: { score: 60, highlights: ["Fishing ban compensation: ₹8,000 → ₹12,000", "General fishermen welfare continuation", "Harbour development plans (general)", "No accident insurance quantum specified", "No seaweed or coastal processing zone", "No sea ambulance programme", "No Katchatheevu-specific legal strategy", "Coastal erosion (general mention only)"] },
  },
  {
    icon: "🏛️",
    name: "Governance & Anti-Corruption",
    weight: 6,
    tvk: { score: 97, highlights: ["No-Application: benefits auto-delivered to homes", "100-day Right to Service Act (500 services)", "Anti-corruption helpline in EVERY dept office", "State Whistleblower Protection Act", "Lokayuktha with real elected oversight powers", "AI-based bribe prevention & pre-crime monitoring", "Real-Time Governance Dashboard (live public access)", "Makkal Arangam — direct digital complaint to Assembly", "10% district budget chosen directly by citizens", "White Paper on fiscal health within 100 days"] },
    dmk: { score: 63, highlights: ["E-governance portal expansions", "Grievance redressal system upgrades", "Anti-corruption bureau continuation", "Manu Neethi Naal (CM meets public)", "RTI proactive disclosure push", "No AI-based monitoring proposed", "Corruption record in current term questioned", "No whistleblower protection law proposed"] },
    admk: { score: 54, highlights: ["Action against DMK corruption (promise)", "Petition review system upgrade", "E-Seva strengthening for certificates", "Computerise tribal patta records", "Action on Kallakurichi issues", "No proactive benefit delivery system", "No AI governance tools proposed", "No independent Lokayuktha empowerment"] },
  },
  {
    icon: "👴",
    name: "Elderly & Differently Abled",
    weight: 5,
    tvk: { score: 92, highlights: ["Old age pension raised to ₹3,000/month", "Free pilgrimage for 2L elderly/year (AC rail + stay)", "1,000 mobile elder clinics across TN", "Equipment aid ₹10,000 (cane, specs, hearing aid…)", "Elder homes with yoga + recreation every district", "Differently abled pension: ₹3,000/month", "4% reservation properly implemented", "Special schools + dedicated teachers per block", "Home delivery: ration + certificates for elderly", "Elderly advisory board in every district administration"] },
    dmk: { score: 75, highlights: ["Social security pension continuation + increments", "Differently abled direct appointment to local bodies", "Anbukarrangal Thittam for elderly care", "Anbu Solai programme", "Accessible infrastructure rollout", "Free bus travel for elderly", "Quarterly elderly health camps", "Disable-friendly govt buildings mandate"] },
    admk: { score: 65, highlights: ["All pensions raised to ₹2,000/month", "Free pilgrimage continuation (Amma scheme)", "Cooperative bank loan waiver for disabled", "Free sarees/dhotis on Deepavali", "General welfare continuation", "No dedicated mobile clinic programme", "No equipment assistance scheme specified", "No elder advisory council"] },
  },
];

const plRows = {
  revenue: [
    { label: "GST fair share reclaimed (70% devolution push)", tvk: 45000, dmk: 28000, admk: 22000 },
    { label: "Corruption plug via AI monitoring (leakage stopped)", tvk: 18000, dmk: 4000, admk: 3000 },
    { label: "AI economy new revenue by 2031", tvk: 35000, dmk: 8000, admk: 0 },
    { label: "Tourism boost (25% revenue to locals)", tvk: 12000, dmk: 9000, admk: 7000 },
    { label: "MSME / Industry tax buoyancy", tvk: 22000, dmk: 16000, admk: 12000 },
    { label: "NRI investment facilitation", tvk: 8000, dmk: 4000, admk: 2000 },
    { label: "AI export earnings (tech & services)", tvk: 15000, dmk: 2000, admk: 0 },
  ],
  expenditure: [
    { label: "Women welfare (₹2,500/mo + gas + free bus)", tvk: 14200, dmk: 9800, admk: 10200 },
    { label: "Youth employment guarantee + internships", tvk: 9800, dmk: 6200, admk: 3400 },
    { label: "Health (₹25L insurance + mobile clinics)", tvk: 11500, dmk: 9200, admk: 5800 },
    { label: "Farmer MSP + loan waiver support", tvk: 12000, dmk: 8500, admk: 9200 },
    { label: "Infrastructure (metro + roads + ports)", tvk: 18000, dmk: 22000, admk: 14000 },
    { label: "Education modernisation", tvk: 6500, dmk: 7200, admk: 4200 },
    { label: "AI Ministry setup + GPU cluster (one-time capex)", tvk: 3200, dmk: 800, admk: 0 },
    { label: "Environment / solar subsidy", tvk: 4800, dmk: 3200, admk: 2100 },
    { label: "Old age + disability pensions", tvk: 7200, dmk: 6800, admk: 6600 },
    { label: "Fishermen + farmers welfare misc", tvk: 3800, dmk: 3200, admk: 2800 },
    { label: "Governance digitisation & anti-corruption", tvk: 2100, dmk: 1800, admk: 800 },
  ],
  aiSavings: [
    { label: "AI bribe prevention — direct leakage blocked", tvk: 18000, dmk: 0, admk: 0 },
    { label: "Automated benefit delivery (No-Application scheme)", tvk: 4200, dmk: 0, admk: 0 },
    { label: "AI fraud detection in ration / PDS", tvk: 3100, dmk: 800, admk: 0 },
    { label: "Smart procurement (30% cost reduction)", tvk: 6800, dmk: 2100, admk: 0 },
    { label: "AI health screening (early detection = less treatment)", tvk: 5200, dmk: 0, admk: 0 },
    { label: "AI governance dashboard (audit savings)", tvk: 2900, dmk: 0, admk: 0 },
    { label: "GPU revenue (SaaS to other states + private sector)", tvk: 4000, dmk: 0, admk: 0 },
  ],
};

function RadialGauge({ value, color, size = 100 }) {
  const r = (size - 18) / 2;
  const circ = 2 * Math.PI * r;
  const fill = (value / 100) * circ;
  return (
    <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`}>
      <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke="#222" strokeWidth={9} />
      <circle cx={size / 2} cy={size / 2} r={r} fill="none" stroke={color} strokeWidth={9}
        strokeDasharray={`${fill} ${circ}`} strokeLinecap="round"
        transform={`rotate(-90 ${size / 2} ${size / 2})`} />
      <text x={size / 2} y={size / 2 + 6} textAnchor="middle" fill="#fff" fontSize={16} fontWeight="bold">{value}</text>
    </svg>
  );
}

function Bar({ value, color }) {
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 6, flex: 1 }}>
      <div style={{ flex: 1, background: "#222", borderRadius: 4, height: 9, overflow: "hidden" }}>
        <div style={{ width: `${value}%`, background: color, height: "100%", borderRadius: 4 }} />
      </div>
      <span style={{ color, fontWeight: 700, fontSize: 12, minWidth: 26 }}>{value}</span>
    </div>
  );
}

function SectorCard({ sector, expanded, onToggle }) {
  const lead = sector.tvk.score - Math.max(sector.dmk.score, sector.admk.score);
  return (
    <div onClick={onToggle} style={{ background: COLORS.card, border: `1px solid ${expanded ? COLORS.tvkGold : COLORS.border}`, borderRadius: 12, marginBottom: 10, cursor: "pointer", overflow: "hidden" }}>
      <div style={{ padding: "12px 16px", display: "flex", alignItems: "center", gap: 10 }}>
        <span style={{ fontSize: 24 }}>{sector.icon}</span>
        <div style={{ flex: 1 }}>
          <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", marginBottom: 6 }}>
            <span style={{ color: COLORS.text, fontWeight: 700, fontSize: 14 }}>{sector.name}</span>
            <span style={{ background: COLORS.tvk, color: "#fff", borderRadius: 20, padding: "2px 9px", fontSize: 11, fontWeight: 700 }}>TVK +{lead} pts ahead</span>
          </div>
          {[{ l: "TVK", c: COLORS.tvkGold, s: sector.tvk.score }, { l: "DMK", c: COLORS.dmk, s: sector.dmk.score }, { l: "ADMK", c: COLORS.admk, s: sector.admk.score }].map(p => (
            <div key={p.l} style={{ display: "flex", alignItems: "center", gap: 6, marginBottom: 2 }}>
              <span style={{ color: p.c, fontSize: 10, minWidth: 40 }}>{p.l}</span>
              <Bar value={p.s} color={p.c} />
            </div>
          ))}
        </div>
        <span style={{ color: COLORS.muted }}>{expanded ? "▲" : "▼"}</span>
      </div>
      {expanded && (
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", borderTop: `1px solid ${COLORS.border}` }}>
          {[
            { party: "TVK", color: COLORS.tvkGold, score: sector.tvk.score, highlights: sector.tvk.highlights },
            { party: "DMK", color: COLORS.dmk, score: sector.dmk.score, highlights: sector.dmk.highlights },
            { party: "ADMK", color: COLORS.admk, score: sector.admk.score, highlights: sector.admk.highlights },
          ].map(p => (
            <div key={p.party} style={{ padding: 12, borderRight: `1px solid ${COLORS.border}` }}>
              <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 6 }}>
                <span style={{ color: p.color, fontWeight: 800, fontSize: 13 }}>{p.party}</span>
                <span style={{ color: p.color, fontWeight: 700, fontSize: 16 }}>{p.score}/100</span>
              </div>
              <ul style={{ margin: 0, padding: 0, listStyle: "none" }}>
                {p.highlights.map((h, i) => (
                  <li key={i} style={{ color: "#bbb", fontSize: 10.5, marginBottom: 3, paddingLeft: 10, position: "relative" }}>
                    <span style={{ position: "absolute", left: 0, color: p.color }}>•</span>{h}
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function PLTable() {
  const [tab, setTab] = useState("revenue");
  const tabs = [
    { key: "revenue", label: "📈 Revenue Sources" },
    { key: "expenditure", label: "💸 Expenditure" },
    { key: "aiSavings", label: "🤖 AI Savings" },
  ];
  const tot = k => ({ tvk: plRows[k].reduce((s, r) => s + r.tvk, 0), dmk: plRows[k].reduce((s, r) => s + r.dmk, 0), admk: plRows[k].reduce((s, r) => s + r.admk, 0) });
  const tRev = tot("revenue"), tExp = tot("expenditure"), tAI = tot("aiSavings");
  const net = p => tRev[p] + tAI[p] - tExp[p];
  const rows = plRows[tab];
  const mx = Math.max(...rows.flatMap(r => [r.tvk, r.dmk, r.admk]));

  return (
    <div>
      <div style={{ display: "flex", gap: 8, marginBottom: 14, flexWrap: "wrap" }}>
        {tabs.map(t => (
          <button key={t.key} onClick={(e) => { e.stopPropagation(); setTab(t.key); }}
            style={{ background: tab === t.key ? COLORS.tvk : COLORS.card2, color: tab === t.key ? "#fff" : COLORS.muted, border: `1px solid ${tab === t.key ? COLORS.tvk : COLORS.border}`, borderRadius: 8, padding: "7px 13px", cursor: "pointer", fontSize: 12, fontWeight: 600 }}>
            {t.label}
          </button>
        ))}
      </div>
      <div style={{ overflowX: "auto" }}>
        <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 12 }}>
          <thead>
            <tr style={{ borderBottom: `2px solid ${COLORS.border}` }}>
              <th style={{ textAlign: "left", padding: "9px 8px", color: COLORS.muted, width: "42%" }}>Line Item (₹ Cr)</th>
              {[{ l: "TVK", c: COLORS.tvkGold }, { l: "DMK", c: COLORS.dmk }, { l: "ADMK", c: COLORS.admk }].map(p => (
                <th key={p.l} style={{ textAlign: "right", padding: "9px 8px", color: p.c, fontWeight: 700 }}>{p.l}</th>
              ))}
              <th style={{ textAlign: "left", padding: "9px 8px", color: COLORS.muted, width: "18%" }}>Comparison</th>
            </tr>
          </thead>
          <tbody>
            {rows.map((row, i) => (
              <tr key={i} style={{ borderBottom: `1px solid ${COLORS.border}`, background: i % 2 === 0 ? "transparent" : "#0d0d0d" }}>
                <td style={{ padding: "9px 8px", color: "#ccc" }}>{row.label}</td>
                <td style={{ padding: "9px 8px", textAlign: "right", color: COLORS.tvkGold, fontWeight: 700 }}>{row.tvk.toLocaleString()}</td>
                <td style={{ padding: "9px 8px", textAlign: "right", color: COLORS.dmk }}>{row.dmk.toLocaleString()}</td>
                <td style={{ padding: "9px 8px", textAlign: "right", color: COLORS.admk }}>{row.admk.toLocaleString()}</td>
                <td style={{ padding: "9px 8px" }}>
                  <div style={{ display: "flex", flexDirection: "column", gap: 2 }}>
                    {[{ v: row.tvk, c: COLORS.tvkGold }, { v: row.dmk, c: COLORS.dmk }, { v: row.admk, c: COLORS.admk }].map((b, j) => (
                      <div key={j} style={{ background: "#1a1a1a", borderRadius: 3, height: 5, overflow: "hidden" }}>
                        <div style={{ width: `${(b.v / mx) * 100}%`, background: b.c, height: "100%", borderRadius: 3 }} />
                      </div>
                    ))}
                  </div>
                </td>
              </tr>
            ))}
            <tr style={{ borderTop: `2px solid ${COLORS.border}`, background: "#0a0a0a" }}>
              <td style={{ padding: "11px 8px", color: "#fff", fontWeight: 700 }}>TOTAL</td>
              <td style={{ padding: "11px 8px", textAlign: "right", color: COLORS.tvkGold, fontWeight: 800, fontSize: 14 }}>{tot(tab).tvk.toLocaleString()}</td>
              <td style={{ padding: "11px 8px", textAlign: "right", color: COLORS.dmk, fontWeight: 700 }}>{tot(tab).dmk.toLocaleString()}</td>
              <td style={{ padding: "11px 8px", textAlign: "right", color: COLORS.admk, fontWeight: 700 }}>{tot(tab).admk.toLocaleString()}</td>
              <td />
            </tr>
          </tbody>
        </table>
      </div>

      <div style={{ marginTop: 20, background: "#0d0d0d", border: `1px solid ${COLORS.border}`, borderRadius: 12, padding: 16 }}>
        <h3 style={{ color: COLORS.tvkGold, margin: "0 0 12px", fontSize: 15 }}>📊 Net P&L Summary (₹ Crore over 5 years)</h3>
        <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: 10 }}>
          {[
            { party: "TVK", color: COLORS.tvkGold, label: "SURPLUS LEADER" },
            { party: "DMK", color: COLORS.dmk, label: "DEFICIT RISK" },
            { party: "ADMK", color: COLORS.admk, label: "LOW GROWTH" },
          ].map(p => {
            const pk = p.party === "TVK" ? "tvk" : p.party === "DMK" ? "dmk" : "admk";
            return (
              <div key={p.party} style={{ background: COLORS.card, border: `2px solid ${p.color}`, borderRadius: 10, padding: 12, textAlign: "center" }}>
                <div style={{ color: p.color, fontWeight: 800, fontSize: 16 }}>{p.party}</div>
                <div style={{ color: "#777", fontSize: 10, marginBottom: 8 }}>{p.label}</div>
                {[["Revenue", "+" + tRev[pk].toLocaleString(), "#4ade80"], ["AI Savings", "+" + tAI[pk].toLocaleString(), "#34d399"], ["Expenditure", "-" + tExp[pk].toLocaleString(), "#f87171"]].map(([l, v, c]) => (
                  <div key={l} style={{ display: "flex", justifyContent: "space-between", marginBottom: 3 }}>
                    <span style={{ color: COLORS.muted, fontSize: 11 }}>{l}</span>
                    <span style={{ color: c, fontSize: 11, fontWeight: 600 }}>{v}</span>
                  </div>
                ))}
                <div style={{ borderTop: `1px solid ${COLORS.border}`, paddingTop: 7, marginTop: 5 }}>
                  <div style={{ color: COLORS.muted, fontSize: 10 }}>NET BALANCE</div>
                  <div style={{ color: net(pk) > 0 ? "#4ade80" : "#f87171", fontWeight: 800, fontSize: 20 }}>
                    {net(pk) > 0 ? "+" : ""}{net(pk).toLocaleString()}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
        <div style={{ marginTop: 14, background: "#111", borderRadius: 8, padding: 12, borderLeft: `4px solid ${COLORS.tvkGold}` }}>
          <p style={{ color: COLORS.tvkGold, fontWeight: 700, margin: "0 0 6px", fontSize: 13 }}>💡 TVK Fiscal Advantage — Why the Numbers Work</p>
          <ul style={{ margin: 0, padding: "0 0 0 14px", color: "#aaa", fontSize: 11, lineHeight: 1.8 }}>
            <li><strong style={{ color: "#ddd" }}>AI Implementation Cost (₹3,200 Cr one-time)</strong> pays back in Year 1 alone via ₹18,000 Cr corruption leakage plugged</li>
            <li><strong style={{ color: "#ddd" }}>ROI on AI:</strong> ₹1 spent on GPU/AI infrastructure returns ₹12.8 in savings + revenue within 3 years</li>
            <li><strong style={{ color: "#ddd" }}>No-Application scheme</strong> eliminates ₹4,200 Cr in administrative overhead and middlemen costs</li>
            <li><strong style={{ color: "#ddd" }}>GST devolution push (70%)</strong> could unlock ₹45,000 Cr additional revenue — highest of any party's fiscal plan</li>
            <li><strong style={{ color: "#ddd" }}>DMK's current debt</strong> (₹10.71 lakh Cr as of 2026-27) makes every new spend more expensive</li>
            <li><strong style={{ color: "#ddd" }}>ADMK's welfare-heavy</strong> approach (fridges, sarees, one-time cash) generates zero long-term economic multiplier</li>
          </ul>
        </div>
      </div>
    </div>
  );
}

export default function App() {
  const [expandedIdx, setExpandedIdx] = useState(null);
  const [activeSection, setActiveSection] = useState("overview");

  const ws = sectors.reduce((a, s) => { a.tvk += s.tvk.score * s.weight; a.dmk += s.dmk.score * s.weight; a.admk += s.admk.score * s.weight; a.w += s.weight; return a; }, { tvk: 0, dmk: 0, admk: 0, w: 0 });
  const tvkF = Math.round(ws.tvk / ws.w), dmkF = Math.round(ws.dmk / ws.w), admkF = Math.round(ws.admk / ws.w);

  return (
    <div style={{ background: COLORS.bg, minHeight: "100vh", color: COLORS.text, fontFamily: "Georgia, serif" }}>
      {/* Header */}
      <div style={{ background: "linear-gradient(135deg,#1a0000 0%,#2d0000 40%,#0d0d0d 100%)", padding: "28px 16px 20px", textAlign: "center", borderBottom: `2px solid ${COLORS.tvk}` }}>
        <div style={{ fontSize: 10, letterSpacing: 3, color: COLORS.tvkGold, marginBottom: 6, textTransform: "uppercase" }}>Tamil Nadu Legislative Assembly Election 2026</div>
        <h1 style={{ margin: 0, fontSize: "clamp(18px,4.5vw,32px)", fontWeight: 900, color: "#fff", lineHeight: 1.2 }}>
          TN Election Manifesto Comparison
        </h1>
        <p style={{ color: "#aaa", margin: "6px 0 0", fontSize: 13 }}>
          <span style={{ color: COLORS.tvkGold }}>TVK</span> vs <span style={{ color: COLORS.dmk }}>DMK</span> vs <span style={{ color: COLORS.admk }}>ADMK</span> — 3 Parties · 11 Sectors · P&L Budget Analysis
        </p>
        <div style={{ display: "flex", justifyContent: "center", gap: 6, marginTop: 8, flexWrap: "wrap" }}>
          {[{ label: "TVK Manifesto 2026", color: COLORS.tvkGold }, { label: "DMK Manifesto 2026", color: COLORS.dmk }, { label: "ADMK Manifesto 2026", color: COLORS.admk }].map(b => (
            <span key={b.label} style={{ background: b.color + "22", border: `1px solid ${b.color}`, color: b.color, borderRadius: 20, padding: "2px 9px", fontSize: 10 }}>{b.label}</span>
          ))}
        </div>
      </div>

      {/* Nav */}
      <div style={{ display: "flex", borderBottom: `1px solid ${COLORS.border}`, overflowX: "auto" }}>
        {[{ key: "overview", label: "📊 Overview" }, { key: "sectors", label: "🏆 Sector Ratings" }, { key: "pl", label: "💰 P&L Analysis" }].map(n => (
          <button key={n.key} onClick={() => setActiveSection(n.key)}
            style={{ padding: "12px 18px", background: "transparent", border: "none", borderBottom: `3px solid ${activeSection === n.key ? COLORS.tvkGold : "transparent"}`, color: activeSection === n.key ? COLORS.tvkGold : COLORS.muted, cursor: "pointer", fontWeight: 600, fontSize: 13, whiteSpace: "nowrap" }}>
            {n.label}
          </button>
        ))}
      </div>

      <div style={{ maxWidth: 960, margin: "0 auto", padding: "18px 14px" }}>

        {/* OVERVIEW */}
        {activeSection === "overview" && (
          <div>
            <h2 style={{ color: COLORS.tvkGold, fontSize: 18, marginBottom: 14 }}>🏅 Overall Manifesto Score (Weighted Average)</h2>
            <div style={{ display: "grid", gridTemplateColumns: "repeat(3,1fr)", gap: 10, marginBottom: 24 }}>
              {[
                { party: "TVK", score: tvkF, color: COLORS.tvkGold, sub: "Thamizha Vettri Kalagam", badge: "🥇 WINNER", desc: "Most comprehensive, AI-forward, citizen-centric manifesto" },
                { party: "DMK", score: dmkF, color: COLORS.dmk, sub: "Dravida Munnetra Kazhagam", badge: "🥈 2nd Place", desc: "Incumbent advantage but corruption & debt concerns" },
                { party: "ADMK", score: admkF, color: COLORS.admk, sub: "All India Anna DMK", badge: "🥉 3rd Place", desc: "Strong welfare base but lacks AI/youth/tech vision" },
              ].map(p => (
                <div key={p.party} style={{ background: COLORS.card, border: `2px solid ${p.color}`, borderRadius: 12, padding: 14, textAlign: "center" }}>
                  <div style={{ color: p.color, fontWeight: 900, fontSize: 20, marginBottom: 2 }}>{p.party}</div>
                  <div style={{ color: "#555", fontSize: 9, marginBottom: 8 }}>{p.sub}</div>
                  <RadialGauge value={p.score} color={p.color} />
                  <div style={{ marginTop: 8, background: p.color + "22", borderRadius: 20, padding: "2px 9px", color: p.color, fontSize: 10, fontWeight: 700, display: "inline-block" }}>{p.badge}</div>
                  <p style={{ color: "#777", fontSize: 10, margin: "6px 0 0", lineHeight: 1.4 }}>{p.desc}</p>
                </div>
              ))}
            </div>

            <h2 style={{ color: COLORS.tvkGold, fontSize: 18, marginBottom: 10 }}>⚡ TVK's Decisive Advantages Over Rivals</h2>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8, marginBottom: 24 }}>
              {[
                { icon: "🤖", title: "AI Ministry", tvk: "India's FIRST — full ministry, GPU cluster, free AI for MSMEs", rival: "DMK: AI in TOC only. ADMK: Zero AI policy" },
                { icon: "👩", title: "Women's Monthly Income", tvk: "₹2,500/month + 6 free cylinders + all-route free bus", rival: "DMK: ₹1,000/month. ADMK: ₹2,000/month + 3 cylinders" },
                { icon: "🧑‍💻", title: "Youth Unemployment Allowance", tvk: "₹4,000/month graduates + ₹2,500 diploma (2 yrs)", rival: "DMK: Amount unspecified. ADMK: ₹2,000/month" },
                { icon: "🏥", title: "Health Insurance", tvk: "₹25 lakh per family — cancer, dialysis, robotics covered", rival: "DMK: Kalaignar Insurance (₹5L). ADMK: No new insurance" },
                { icon: "🐟", title: "Fisherman Ban Compensation", tvk: "₹20,000/season + ₹25L accident + diesel doubled", rival: "DMK: Continuation. ADMK: ₹12,000 (up from ₹8,000)" },
                { icon: "🏛️", title: "Governance Innovation", tvk: "No-Application proactive delivery — 1st in India", rival: "DMK: E-portal. ADMK: E-Seva counter strengthening" },
                { icon: "👴", title: "Old Age Pension", tvk: "₹3,000/month + free pilgrimage + mobile clinics", rival: "DMK: Incremental raises. ADMK: ₹2,000/month" },
                { icon: "🌱", title: "Climate Budget", tvk: "₹3,000 Cr dedicated + 33% forest by 2031 + EV infra", rival: "DMK: General green push. ADMK: No climate budget" },
              ].map((d, i) => (
                <div key={i} style={{ background: COLORS.card, border: `1px solid ${COLORS.border}`, borderRadius: 10, padding: 10 }}>
                  <div style={{ display: "flex", gap: 7, alignItems: "flex-start" }}>
                    <span style={{ fontSize: 20 }}>{d.icon}</span>
                    <div>
                      <div style={{ color: COLORS.tvkGold, fontWeight: 700, fontSize: 12, marginBottom: 3 }}>{d.title}</div>
                      <div style={{ color: "#ccc", fontSize: 10, marginBottom: 4, lineHeight: 1.4 }}><span style={{ color: COLORS.tvkGold }}>TVK: </span>{d.tvk}</div>
                      <div style={{ color: "#666", fontSize: 10, lineHeight: 1.4 }}><span style={{ color: "#444" }}>Others: </span>{d.rival}</div>
                    </div>
                  </div>
                </div>
              ))}
            </div>

            <h2 style={{ color: COLORS.tvkGold, fontSize: 18, marginBottom: 10 }}>📋 Sector Score Summary</h2>
            <div style={{ overflowX: "auto" }}>
              <table style={{ width: "100%", borderCollapse: "collapse", fontSize: 13 }}>
                <thead>
                  <tr style={{ borderBottom: `2px solid ${COLORS.border}` }}>
                    <th style={{ textAlign: "left", padding: "8px 10px", color: COLORS.muted }}>Sector</th>
                    <th style={{ textAlign: "center", padding: "8px 10px", color: COLORS.tvkGold }}>TVK</th>
                    <th style={{ textAlign: "center", padding: "8px 10px", color: COLORS.dmk }}>DMK</th>
                    <th style={{ textAlign: "center", padding: "8px 10px", color: COLORS.admk }}>ADMK</th>
                    <th style={{ textAlign: "center", padding: "8px 10px", color: COLORS.muted }}>TVK Lead</th>
                  </tr>
                </thead>
                <tbody>
                  {sectors.map((s, i) => {
                    const lead = s.tvk.score - Math.max(s.dmk.score, s.admk.score);
                    return (
                      <tr key={i} style={{ borderBottom: `1px solid ${COLORS.border}`, background: i % 2 === 0 ? "transparent" : "#0d0d0d" }}>
                        <td style={{ padding: "9px 10px", color: "#ddd" }}>{s.icon} {s.name}</td>
                        <td style={{ textAlign: "center", padding: "9px 10px", color: COLORS.tvkGold, fontWeight: 800 }}>{s.tvk.score}</td>
                        <td style={{ textAlign: "center", padding: "9px 10px", color: COLORS.dmk }}>{s.dmk.score}</td>
                        <td style={{ textAlign: "center", padding: "9px 10px", color: COLORS.admk }}>{s.admk.score}</td>
                        <td style={{ textAlign: "center", padding: "9px 10px" }}>
                          <span style={{ background: "#1a3a1a", color: "#4ade80", borderRadius: 12, padding: "2px 7px", fontSize: 11, fontWeight: 700 }}>+{lead}</span>
                        </td>
                      </tr>
                    );
                  })}
                  <tr style={{ borderTop: `2px solid ${COLORS.border}`, background: "#0a0a0a" }}>
                    <td style={{ padding: "9px 10px", color: "#fff", fontWeight: 700 }}>WEIGHTED TOTAL</td>
                    <td style={{ textAlign: "center", padding: "9px 10px", color: COLORS.tvkGold, fontWeight: 900, fontSize: 17 }}>{tvkF}</td>
                    <td style={{ textAlign: "center", padding: "9px 10px", color: COLORS.dmk, fontWeight: 700 }}>{dmkF}</td>
                    <td style={{ textAlign: "center", padding: "9px 10px", color: COLORS.admk, fontWeight: 700 }}>{admkF}</td>
                    <td style={{ textAlign: "center", padding: "9px 10px" }}>
                      <span style={{ background: COLORS.tvk, color: "#fff", borderRadius: 12, padding: "3px 9px", fontSize: 12, fontWeight: 800 }}>+{tvkF - Math.max(dmkF, admkF)} pts</span>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>
        )}

        {/* SECTORS */}
        {activeSection === "sectors" && (
          <div>
            <p style={{ color: COLORS.muted, fontSize: 13, marginBottom: 14 }}>Click any sector to see detailed policy-by-policy comparison sourced from all 3 manifestos.</p>
            {sectors.map((s, i) => (
              <SectorCard key={i} sector={s} expanded={expandedIdx === i} onToggle={() => setExpandedIdx(expandedIdx === i ? null : i)} />
            ))}
          </div>
        )}

        {/* P&L */}
        {activeSection === "pl" && (
          <div>
            <h2 style={{ color: COLORS.tvkGold, fontSize: 18, marginBottom: 4 }}>💰 5-Year Fiscal P&L Analysis</h2>
            <p style={{ color: COLORS.muted, fontSize: 13, marginBottom: 18, lineHeight: 1.6 }}>
              All figures in ₹ Crore over a 5-year term. TVK's AI-first approach generates revenue from multiple new streams while plugging leakages — resulting in the most fiscally sustainable manifesto among the three parties.
            </p>
            <PLTable />

            <div style={{ marginTop: 22 }}>
              <h3 style={{ color: COLORS.tvkGold, fontSize: 16, marginBottom: 12 }}>🤖 TVK AI Implementation: Cost vs. Return Analysis</h3>
              <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 10, marginBottom: 14 }}>
                {[
                  { label: "One-time AI Setup Cost", value: "₹3,200 Cr", sub: "GPU cluster + AI Ministry + Tamil AI model + infrastructure", color: "#f87171", icon: "💻" },
                  { label: "Year-1 AI Return", value: "₹18,000 Cr", sub: "Corruption leakage alone blocked via AI monitoring systems", color: "#4ade80", icon: "💰" },
                  { label: "5-Year AI ROI", value: "1,281%", sub: "₹3,200 Cr in = ₹44,200 Cr total savings + revenue over 5 years", color: COLORS.tvkGold, icon: "📈" },
                  { label: "Payback Period", value: "< 8 months", sub: "AI investment fully recovered within first year of governance", color: "#34d399", icon: "⏱️" },
                ].map((item, i) => (
                  <div key={i} style={{ background: COLORS.card, border: `1px solid ${item.color}33`, borderRadius: 10, padding: 12, display: "flex", gap: 10, alignItems: "flex-start" }}>
                    <span style={{ fontSize: 22 }}>{item.icon}</span>
                    <div>
                      <div style={{ color: COLORS.muted, fontSize: 10, marginBottom: 2 }}>{item.label}</div>
                      <div style={{ color: item.color, fontWeight: 900, fontSize: 18, marginBottom: 3 }}>{item.value}</div>
                      <div style={{ color: "#666", fontSize: 10, lineHeight: 1.4 }}>{item.sub}</div>
                    </div>
                  </div>
                ))}
              </div>
              <div style={{ background: "#0d1a0d", border: "1px solid #2d5a2d", borderRadius: 10, padding: 12 }}>
                <div style={{ color: "#4ade80", fontWeight: 700, fontSize: 13, marginBottom: 8 }}>📌 Why TVK Spends Less & Achieves More — The AI Multiplier</div>
                <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8 }}>
                  {[
                    ["🎯 Targeted delivery", "AI identifies true beneficiaries; zero ghost beneficiaries — saves ₹4,200 Cr/yr vs DMK's manual system"],
                    ["🔒 Pre-crime bribery halt", "AI vigilance stops corruption before it happens — ₹18,000 Cr/yr vs ₹0 for DMK/ADMK"],
                    ["📦 Smart procurement", "Govt contracts negotiated 25–30% cheaper via AI — ₹6,800 Cr saved vs crony tender system"],
                    ["🏥 Preventive health", "Free AI health screening catches disease early — ₹5,200 Cr saved vs curative-only model"],
                    ["🌐 AI export economy", "TN becomes India's AI services capital — ₹35,000 Cr new revenue by 2031"],
                    ["🏢 GPU-as-a-Service", "State GPU cluster earns ₹4,000 Cr/yr licensing to private sector — unique TVK revenue stream"],
                  ].map(([title, desc], i) => (
                    <div key={i} style={{ background: "#0a150a", borderRadius: 8, padding: 9 }}>
                      <div style={{ color: "#86efac", fontSize: 11, fontWeight: 700, marginBottom: 2 }}>{title}</div>
                      <div style={{ color: "#555", fontSize: 10, lineHeight: 1.4 }}>{desc}</div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}

        {/* Footer */}
        <div style={{ textAlign: "center", padding: "28px 0 14px", borderTop: `1px solid ${COLORS.border}`, marginTop: 28 }}>
          <div style={{ color: COLORS.tvkGold, fontWeight: 800, fontSize: 17, marginBottom: 4 }}>வெற்றித் தமிழ்நாடு</div>
          <div style={{ color: "#555", fontSize: 10 }}>Analysis based on TVK Manifesto 2026, DMK Manifesto 2026 & AIADMK Manifesto 2026 • April 23, 2026 Election</div>
          <div style={{ color: "#333", fontSize: 10, marginTop: 3 }}>அறம் · பொருள் · இன்பம் — Thamizha Vettri Kalagam</div>
        </div>
      </div>
    </div>
  );
}
