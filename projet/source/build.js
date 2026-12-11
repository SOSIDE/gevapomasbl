// Genere le document de projet GEVAPOM EDU-CONTROL (Word).
//   cd projet/source && node build.js
// Balisage dans les textes : **gras**, {{a completer}} -> champ rouge a remplir avant soumission.
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, ImageRun, Header, Footer,
  AlignmentType, LevelFormat, HeadingLevel, BorderStyle, WidthType, ShadingType, VerticalAlign,
  PageNumber, PageOrientation, PageBreak, TableOfContents, TabStopType,
} = require("docx");

const ASSETS = path.join(__dirname, "..", "assets");
const OUT = path.join(__dirname, "..", "GEVAPOM_EDU-CONTROL_Document_de_projet.docx");

// ------------------------------------------------------------------ Charte
const BLUE = "0B5FB0", INK = "0A2540", AMBER = "FFB224", PALE = "EEF5FC", LINE = "C9DCF0";
const RED = "C00000", RED_BG = "FDE4E4", GREY = "5B6B7F";
const FONT = "Calibri";
const A4 = { width: 11906, height: 16838 };
const MARGIN = 1134;
const W = A4.width - 2 * MARGIN;          // 9638 (portrait)
const WL = A4.height - 2 * MARGIN;        // 14570 (paysage)

// ------------------------------------------------------------------ Texte
function runs(text, base = {}) {
  const out = [];
  for (const part of String(text).split(/(\*\*[^*]+\*\*|\{\{[^}]+\}\})/)) {
    if (!part) continue;
    if (part.startsWith("**")) out.push(new TextRun({ ...base, text: part.slice(2, -2), bold: true }));
    else if (part.startsWith("{{")) out.push(new TextRun({
      ...base, text: part.startsWith("{{!") ? `[${part.slice(3, -2)}]` : `[À COMPLÉTER : ${part.slice(2, -2)}]`, bold: true, color: RED,
      shading: { type: ShadingType.CLEAR, color: "auto", fill: RED_BG },
    }));
    else out.push(new TextRun({ ...base, text: part }));
  }
  return out;
}
const P = (text, o = {}) => new Paragraph({
  children: runs(text, o.run || {}), alignment: o.align ?? AlignmentType.JUSTIFIED,
  spacing: { after: o.after ?? 120, before: o.before ?? 0, line: 276 }, ...(o.para || {}),
});
const H1 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun(t)] });
const H2 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun(t)] });
const H3 = (t) => new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun(t)] });
const bullets = (items, level = 0) => items.map((t) => new Paragraph({
  numbering: { reference: "puces", level }, children: runs(t),
  spacing: { after: 60, line: 264 }, alignment: AlignmentType.LEFT,
}));
const numbered = (items, ref = "num") => items.map((t) => new Paragraph({
  numbering: { reference: ref, level: 0 }, children: runs(t), spacing: { after: 60, line: 264 },
}));
const pageBreak = () => new Paragraph({ children: [new PageBreak()] });

// ------------------------------------------------------------------ Tableaux
const border = { style: BorderStyle.SINGLE, size: 4, color: LINE };
const borders = { top: border, bottom: border, left: border, right: border };

function cellParas(content, o) {
  const items = Array.isArray(content) ? content : [content];
  return items.map((t) => {
    const s = String(t);
    const isBullet = s.startsWith("- ");
    return new Paragraph({
      children: runs(isBullet ? s.slice(2) : s, { size: o.size ?? 18, bold: o.bold, color: o.color }),
      numbering: isBullet ? { reference: "puces-tab", level: 0 } : undefined,
      alignment: o.align ?? AlignmentType.LEFT, spacing: { after: 40, line: 252 },
    });
  });
}
function cell(content, w, o = {}) {
  return new TableCell({
    width: { size: w, type: WidthType.DXA }, borders, verticalAlign: o.valign ?? VerticalAlign.TOP,
    columnSpan: o.span, rowSpan: o.rowSpan,
    shading: o.fill ? { type: ShadingType.CLEAR, color: "auto", fill: o.fill } : undefined,
    margins: { top: 70, bottom: 70, left: 100, right: 100 },
    children: cellParas(content, o),
  });
}
/** headers: [..], rows: [[..]], widths: [..] (somme = largeur). o.firstBold, o.band, o.groupRows */
function table(headers, rows, widths, o = {}) {
  const total = widths.reduce((a, b) => a + b, 0);
  const head = new TableRow({
    tableHeader: true,
    children: headers.map((h, i) => cell(h, widths[i], { fill: o.headFill ?? BLUE, color: "FFFFFF", bold: true, size: o.size ?? 18 })),
  });
  const body = rows.map((r, ri) => {
    if (r.group) {   // ligne de section pleine largeur
      return new TableRow({ children: [cell(r.group, total, { span: widths.length, fill: r.fill ?? "DCEBFA", bold: true, color: INK, size: o.size ?? 18 })] });
    }
    return new TableRow({
      cantSplit: true,
      children: r.map((c, i) => cell(c, widths[i], {
        fill: (o.firstFill && i === 0) ? o.firstFill : (o.band && ri % 2 ? PALE : undefined),
        bold: o.firstBold && i === 0, size: o.size ?? 18,
        align: (o.center || []).includes(i) ? AlignmentType.CENTER : AlignmentType.LEFT,
      })),
    });
  });
  return new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: widths, rows: [head, ...body] });
}
function box(paragraphs, { fill = PALE, color = BLUE, width = W } = {}) {
  const b = { style: BorderStyle.SINGLE, size: 18, color };
  return new Table({
    width: { size: width, type: WidthType.DXA }, columnWidths: [width],
    rows: [new TableRow({ children: [new TableCell({
      width: { size: width, type: WidthType.DXA },
      borders: { left: b, top: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" }, bottom: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" }, right: { style: BorderStyle.NONE, size: 0, color: "FFFFFF" } },
      shading: { type: ShadingType.CLEAR, color: "auto", fill },
      margins: { top: 140, bottom: 140, left: 220, right: 220 }, children: paragraphs,
    })] })],
  });
}
const spacer = (after = 120) => new Paragraph({ children: [], spacing: { after } });
function gantt(rows, months, widths) {
  // rows : [code, libelle, [mois actifs]] ou {group}
  const headers = ["Code", "Activité", ...months.map((m) => `M${m}`), "Responsable"];
  const total = widths.reduce((a, b) => a + b, 0);
  const head = new TableRow({ tableHeader: true, children: headers.map((h, i) => cell(h, widths[i], { fill: BLUE, color: "FFFFFF", bold: true, size: 17, align: i >= 2 && i < 2 + months.length ? AlignmentType.CENTER : AlignmentType.LEFT })) });
  const body = rows.map((r) => {
    if (r.group) return new TableRow({ children: [cell(r.group, total, { span: headers.length, fill: "DCEBFA", bold: true, color: INK, size: 17 })] });
    const [code, label, active, who] = r;
    return new TableRow({ cantSplit: true, children: [
      cell(code, widths[0], { size: 17, bold: true }), cell(label, widths[1], { size: 17 }),
      ...months.map((m, i) => cell(active.includes(m) ? "■" : "", widths[2 + i], { size: 17, align: AlignmentType.CENTER, color: active.includes(m) ? BLUE : undefined, fill: active.includes(m) ? "BFDCF7" : undefined })),
      cell(who, widths[widths.length - 1], { size: 16 }),
    ] });
  });
  return new Table({ width: { size: total, type: WidthType.DXA }, columnWidths: widths, rows: [head, ...body] });
}

// ------------------------------------------------------------------ Images
const img = (file, w, h) => new ImageRun({ type: "png", data: fs.readFileSync(path.join(ASSETS, file)), transformation: { width: w, height: h }, altText: { title: "GEVAPOM", description: "Logo GEVAPOM ASBL", name: file } });

// ------------------------------------------------------------------ Entete / pied
const header = new Header({ children: [new Paragraph({
  children: [img("logo.png", 128, 35), new TextRun({ text: "\tGEVAPOM EDU-CONTROL · Document de projet", color: GREY, size: 16 })],
  tabStops: [{ type: TabStopType.RIGHT, position: W }],
  border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: AMBER, space: 4 } },
})] });
const headerL = new Header({ children: [new Paragraph({
  children: [img("logo.png", 128, 35), new TextRun({ text: "\tGEVAPOM EDU-CONTROL · Document de projet", color: GREY, size: 16 })],
  tabStops: [{ type: TabStopType.RIGHT, position: WL }],
  border: { bottom: { style: BorderStyle.SINGLE, size: 6, color: AMBER, space: 4 } },
})] });
const footerFor = (width) => new Footer({ children: [new Paragraph({
  tabStops: [{ type: TabStopType.RIGHT, position: width }],
  children: [
    new TextRun({ text: "GEVAPOM ASBL · Av. Kibombo n°031, Bukavu, Sud-Kivu, RD Congo · gevapomeasbl@gmail.com", size: 15, color: GREY }),
    new TextRun({ children: ["\tPage ", PageNumber.CURRENT, " / ", PageNumber.TOTAL_PAGES], size: 16, color: GREY }),
  ],
})] });

// ================================================================== CONTENU
const cover = [
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 600, after: 360 }, children: [img("logo-vertical.png", 300, 229)] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 80 }, children: [new TextRun({ text: "PROPOSITION DE PROJET", bold: true, color: AMBER, size: 24, characterSpacing: 60 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 160 }, children: [new TextRun({ text: "GEVAPOM EDU-CONTROL", bold: true, color: INK, size: 56 })] }),
  new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 480 }, children: [new TextRun({ text: "Système intégré de numérisation de l’inspection scolaire, de la carte éducative et de la gouvernance décentralisée", color: BLUE, size: 28 })] }),
  table(["Rubrique", "Information"], [
    ["Organisation porteuse", "GEVAPOM ASBL — Groupe Engagé pour les Valeurs Positives des Ménages"],
    ["Bailleur de fonds", "{{nom de l’organisation / du bailleur sollicité}}"],
    ["Programme / appel à propositions", "{{intitulé et référence de l’appel}}"],
    ["Zone d’intervention", "Sous-division éducationnelle / pool d’inspection pilote, province du Sud-Kivu, RD Congo — {{nom exact de la sous-division pilote}}"],
    ["Durée", "6 mois (phase pilote et déploiement initial)"],
    ["Montant sollicité", "{{montant en USD / EUR}}"],
    ["Date de soumission", "{{jj/mm/aaaa}}"],
  ], [3000, W - 3000], { firstBold: true, firstFill: PALE, size: 20 }),
  spacer(240),
  box([
    new Paragraph({ children: [new TextRun({ text: "⚠  Avant soumission", bold: true, color: RED, size: 22 })], spacing: { after: 80 } }),
    P("Tous les champs signalés **en rouge** par la mention [À COMPLÉTER : …] doivent être renseignés (bailleur, montants, effectifs de la zone pilote, références). Supprimer ce cadre une fois le document finalisé.", { run: { size: 20 } }),
  ], { fill: RED_BG, color: RED }),
  pageBreak(),
];

const toc = [
  new Paragraph({ children: [new TextRun({ text: "Table des matières", bold: true, color: INK, size: 32 })], spacing: { after: 200 } }),
  new TableOfContents("Table des matières", { hyperlink: true, headingStyleRange: "1-2" }),
  pageBreak(),
];

const sigles = [
  H1("Sigles et abréviations"),
  table(["Sigle", "Signification"], [
    ["AAP", "Redevabilité envers les populations affectées (Accountability to Affected Populations)"],
    ["ASBL", "Association sans but lucratif"],
    ["CAD-OCDE", "Comité d’aide au développement de l’Organisation de coopération et de développement économiques"],
    ["DQA", "Évaluation de la qualité des données (Data Quality Assessment)"],
    ["EDU-NC", "Ministère de l’Éducation nationale et Nouvelle citoyenneté"],
    ["IPP", "Inspecteur principal provincial / Inspection principale provinciale"],
    ["KPI", "Indicateur clé de performance"],
    ["MEAL", "Suivi, évaluation, redevabilité et apprentissage (Monitoring, Evaluation, Accountability and Learning)"],
    ["MoU", "Protocole d’accord (Memorandum of Understanding)"],
    ["PSEA", "Protection contre l’exploitation et les abus sexuels"],
    ["PTF", "Partenaires techniques et financiers"],
    ["QR Code", "Code-barres bidimensionnel d’authentification"],
    ["RBAC", "Contrôle d’accès basé sur les rôles"],
    ["SECOPE", "Service de contrôle et de la paie des enseignants"],
    ["SIG", "Système d’information géographique"],
    ["TIC", "Technologies de l’information et de la communication"],
  ], [1800, W - 1800], { firstBold: true, band: true }),
];

const resume = [
  H1("1. Résumé exécutif"),
  P("Dans le Sud-Kivu, les bureaux des zones éducationnelles — sous-divisions, pools d’inspection primaire et secondaire, inspection principale provinciale — assurent le contrôle de la qualité pédagogique, l’administration du personnel enseignant et la collecte des statistiques scolaires. Ils le font encore presque entièrement sur papier : les rapports d’inspection arrivent avec plusieurs semaines de retard, la carte scolaire n’est pas numérisée, les actes administratifs sont exposés à la falsification et les incidents graves remontent lentement vers la hiérarchie."),
  P("**GEVAPOM EDU-CONTROL** propose une plateforme numérique unifiée, conçue pour un environnement à faible connectivité, qui couvre quatre fonctions : (1) l’inspection mobile hors-ligne et la carte scolaire géolocalisée ; (2) la gestion du personnel et des actes officiels authentifiés par QR Code ; (3) les évaluations standardisées et la remédiation pédagogique ; (4) un cockpit décisionnel et un guichet d’alerte rapide."),
  P("Sur 6 mois, le projet pilote équipera et formera les inspecteurs d’une sous-division éducationnelle, recensera et géolocalisera **30 à 50 écoles pilotes**, dématérialisera **100 % des missions d’inspection** de la zone et vise une **réduction de 70 % du temps** consacré à la rédaction et à la compilation des rapports. Un dispositif MEAL complet (étude de base, suivi mensuel, revue à mi-parcours, évaluation finale, mécanisme de plaintes et de retour d’information) mesurera ces changements et préparera le passage à l’échelle provinciale."),
  P("GEVAPOM ASBL, active depuis 2003 à Bukavu, a déjà conduit des projets financés par la MONUSCO, le PNUD, la FAO, l’IRC et l’Union européenne (via Louvain Coopération), dont un projet de logiciel de gestion scolaire déployé dans 8 établissements de Bukavu, à l’origine de la présente initiative."),
  spacer(),
  table(["Élément", "Synthèse"], [
    ["Objectif général", "Contribuer à l’amélioration de la qualité de l’enseignement et de la gouvernance scolaire au Sud-Kivu par la numérisation intégrée des services des zones éducationnelles."],
    ["Objectif spécifique", "Les bureaux de la zone éducationnelle pilote pilotent l’inspection, la planification, l’administration du personnel et le suivi pédagogique de 30 à 50 écoles au moyen d’un système numérique intégré, fiable et sécurisé."],
    ["Résultats attendus", ["R1 — Inspection mobile dématérialisée", "R2 — Carte scolaire numérique (SIG)", "R3 — Gestion RH et actes sécurisés par QR Code", "R4 — Évaluations standardisées et remédiation", "R5 — Cockpit décisionnel et alerte rapide", "R6 — Capacités renforcées et appropriation institutionnelle"]],
    ["Bénéficiaires directs", "Inspecteurs et chefs de pool ({{nombre}}), agents de la sous-division ({{nombre}}), 30 à 50 chefs d’établissement"],
    ["Bénéficiaires indirects", "Enseignants ({{nombre}}) et élèves ({{nombre}}) des écoles pilotes, parents, autorités éducatives provinciales, PTF"],
    ["Budget total", "{{montant total}} — dont montant sollicité : {{montant}} ; contribution GEVAPOM : {{montant}}"],
  ], [2600, W - 2600], { firstBold: true, firstFill: PALE }),
];

const orga = [
  H1("2. Présentation de l’organisation porteuse"),
  H2("2.1 Identité"),
  table(["Rubrique", "Information"], [
    ["Dénomination", "Groupe Engagé pour les Valeurs Positives des Ménages (GEVAPOM ASBL)"],
    ["Statut juridique", "Association sans but lucratif de droit congolais"],
    ["Création et reconnaissance", "Certificat de dépôt du 24/06/2003 ; autorisation provisoire de fonctionnement du Gouverneur de la province du Sud-Kivu (N°01/332/CAB/GOUPRO-SK/2009) ; enregistrement F.92/14.769 — {{vérifier les références et ajouter le numéro de personnalité juridique s’il existe}}"],
    ["Siège", "Avenue Kibombo n°031 (après CERUKI/ISP), Bukavu, Sud-Kivu, RD Congo"],
    ["Contacts", "+243 997 758 001 · +243 813 512 900 · gevapomeasbl@gmail.com"],
    ["Gouvernance", "Conseil d’administration présidé par Dr Neema Rukungu ; coordination assurée par M. Olivier Missy Bivunga — {{confirmer la composition actuelle}}"],
    ["Documents institutionnels", "Statuts, règlement d’ordre intérieur, F.92, autorisation de fonctionnement, certificat d’enregistrement du Ministère de la Justice, manuel de procédures administratives et financières, code de conduite, politique antifraude, politique genre, politique de lutte contre le harcèlement sexuel"],
  ], [2600, W - 2600], { firstBold: true, firstFill: PALE }),
  H2("2.2 Mission et domaines d’intervention"),
  P("GEVAPOM œuvre pour la promotion des valeurs positives au sein des ménages et des communautés du Sud-Kivu : éducation, cohésion sociale et paix, relèvement communautaire et sécurité alimentaire, autonomisation des jeunes par le numérique. Son emblème — une mère portant son enfant et tendant la main — traduit cet engagement envers les familles."),
  H2("2.3 Expérience pertinente"),
  table(["Période", "Partenaire", "Projet", "Zone", "Montant"], [
    ["2008–2009", "FAO (projet OSRO/DRC/810/BEL)", "Distribution d’intrants et d’outils agricoles (semences de maïs, soja, haricot ; houes, machettes) aux ménages vulnérables", "Walungu – Burhinyi", "{{à confirmer}}"],
    ["2009–2010", "PNUD", "Sensibilisation de 500 bénéficiaires à la cohésion sociale et pacification des communautés de Lurhala (certificat d’achèvement délivré)", "Walungu – Lurhala", "{{à confirmer}}"],
    ["{{année}}", "International Rescue Committee (IRC)", "Éducation à la paix et renforcement de la cohésion sociale des communautés (accord bipartite)", "Kaziba", "{{à confirmer}}"],
    ["2021–2022", "MONUSCO (projet à impact rapide)", "Réduction de l’insécurité nocturne par l’installation de l’éclairage solaire public ; 85 020 bénéficiaires directs", "Nyangezi, Walungu", "49 888 USD"],
    ["2024–2025", "Union européenne via Louvain Coopération (programme FIL)", "Appui à l’entrepreneuriat de jeunes informaticiens : conception et déploiement d’un logiciel de gestion dans 8 établissements scolaires", "Bukavu (Ibanda, Kadutu, Bagira)", "35 355 EUR"],
  ], [1150, 1900, 3488, 1700, 1400], { band: true, size: 17 }),
  spacer(),
  P("Le projet 2024–2025 a démontré la capacité de GEVAPOM à concevoir, déployer et accompagner une solution numérique dans des écoles de Bukavu ; EDU-CONTROL étend cette expérience de l’échelle de l’établissement à celle de l’administration éducative."),
];

const contexte = [
  H1("3. Contexte et justification"),
  H2("3.1 Contexte général"),
  P("Dans le système éducatif congolais, les bureaux des zones éducationnelles (sous-divisions de l’Éducation nationale et Nouvelle citoyenneté, pools d’inspection primaire et secondaire, inspections principales provinciales) constituent le maillon opérationnel chargé du contrôle de la qualité pédagogique, de l’administration du personnel enseignant et de la collecte des statistiques scolaires. La mise en œuvre de la gratuité de l’enseignement de base a fortement accru les effectifs et, avec eux, la charge de contrôle et de suivi."),
  P("La province du Sud-Kivu connaît par ailleurs un contexte sécuritaire et humanitaire volatil, marqué par des déplacements de population, des interruptions de scolarité et des difficultés d’accès à certaines zones. Dans ce contexte, disposer d’informations fiables, rapides et géolocalisées sur l’état des écoles devient une condition de la réponse éducative. {{actualiser l’analyse du contexte sécuritaire et administratif de la zone pilote à la date de soumission}}"),
  H2("3.2 Problèmes identifiés"),
  table(["Problème", "Manifestations", "Conséquences"], [
    ["Traitement manuel des inspections", "Rapports pédagogiques, administratifs et financiers rédigés sur papier puis saisis tardivement", "Retards de plusieurs semaines dans la prise de décision ; recommandations non suivies"],
    ["Absence de carte scolaire numérique", "Pas de base géolocalisée des écoles, des effectifs et de l’état des infrastructures", "Allocation inéquitable des ressources (bancs, manuels, réhabilitation, affectations)"],
    ["Vulnérabilité des actes administratifs", "Archivage physique précaire des dossiers enseignants ; documents falsifiables", "Lenteurs, fraude documentaire, perte de confiance"],
    ["Faible capacité d’analyse pédagogique", "Compilation manuelle des résultats d’examens blancs et jurys", "Impossible de cibler rapidement les écoles et disciplines en difficulté"],
    ["Absence d’alerte rapide", "Incidents (sinistres, fermetures liées à l’insécurité, absentéisme, entraves à la gratuité) remontés lentement", "Réponse tardive, élèves privés d’école plus longtemps"],
  ], [2600, 3600, W - 6200], { firstBold: true, band: true }),
  H2("3.3 Arbre à problèmes (synthèse)"),
  box([
    P("**Problème central :** les autorités éducatives de la zone pilote ne disposent pas d’informations fiables, rapides et sécurisées pour piloter la qualité de l’enseignement.", { after: 80 }),
    P("**Causes principales :** procédures papier ; absence d’outils adaptés au hors-ligne ; équipements insuffisants ; faibles compétences numériques ; absence de référentiel unique des écoles et du personnel.", { after: 80 }),
    P("**Effets :** décisions tardives ; ressources mal ciblées ; fraude documentaire ; appui pédagogique peu ciblé ; faible redevabilité envers les familles.", { after: 0 }),
  ]),
  H2("3.4 Données de référence de la zone pilote"),
  table(["Indicateur de contexte", "Valeur", "Source"], [
    ["Nombre d’écoles de la sous-division pilote (primaire / secondaire)", "{{nombre}}", "{{annuaire statistique / sous-division}}"],
    ["Nombre d’élèves (filles / garçons)", "{{nombre}}", "{{source}}"],
    ["Nombre d’enseignants (femmes / hommes)", "{{nombre}}", "{{source}}"],
    ["Nombre d’inspecteurs itinérants", "{{nombre}}", "{{source}}"],
    ["Taux de couverture actuel des inspections", "À établir lors de l’étude de base", "Étude de base (M1)"],
    ["Délai moyen actuel de transmission d’un rapport d’inspection", "À établir lors de l’étude de base", "Étude de base (M1)"],
  ], [4400, 2400, W - 6800], { band: true }),
  H2("3.5 Justification de l’intervention"),
  P("Le projet répond directement aux faiblesses identifiées. Il s’appuie sur des technologies éprouvées et adaptées au terrain (application mobile fonctionnant sans réseau, synchronisation différentielle, interface web légère), sur l’expérience de GEVAPOM dans la gestion scolaire numérique à Bukavu, et sur une démarche d’appropriation par l’administration éducative dès la conception. Il est aligné sur les priorités nationales de qualité de l’enseignement, de transparence de la gestion du personnel et de modernisation de l’administration publique."),
];

const parties = [
  H1("4. Analyse des parties prenantes"),
  table(["Partie prenante", "Intérêt / rôle dans le projet", "Influence", "Stratégie d’implication"], [
    ["Inspection principale provinciale (IPP)", "Commanditaire institutionnel ; utilisateur du cockpit", "Élevée", "MoU, comité de pilotage, restitution"],
    ["Sous-division éducationnelle pilote", "Utilisateur principal ; hébergement des procédures", "Élevée", "Co-conception des fiches, formation, points focaux"],
    ["Inspecteurs et chefs de pool", "Utilisateurs de l’application mobile", "Moyenne", "Ateliers de conception, formation pratique, accompagnement terrain"],
    ["Chefs d’établissement", "Destinataires des rapports ; émetteurs d’alertes et de données", "Moyenne", "Sensibilisation, formation, mécanisme de retour d’information"],
    ["Enseignants", "Bénéficiaires du registre et des actes sécurisés", "Faible à moyenne", "Information, accès à la vérification des actes"],
    ["Parents et comités de parents (COPA)", "Bénéficiaires d’une meilleure qualité et transparence", "Faible", "Information, canal de plaintes"],
    ["Cluster Éducation / PTF", "Utilisateurs de la cartographie, financement", "Moyenne", "Partage des données agrégées, réunions de coordination"],
    ["Bailleur : {{nom du bailleur}}", "Financement, suivi", "Élevée", "Rapports périodiques, visites de suivi"],
  ], [2700, 3000, 1200, W - 6900], { firstBold: true, band: true }),
];

const objectifs = [
  H1("5. Objectifs, résultats et activités"),
  H2("5.1 Objectif général"),
  P("Contribuer à l’amélioration de la qualité de l’enseignement et de la gouvernance scolaire au Sud-Kivu à travers la numérisation intégrée des services d’inspection, de la carte scolaire et de l’administration des zones éducationnelles."),
  H2("5.2 Objectif spécifique"),
  P("Les bureaux de la zone éducationnelle pilote pilotent l’inspection, la planification, l’administration du personnel et le suivi pédagogique de 30 à 50 écoles au moyen d’un système numérique intégré, fiable et sécurisé."),
  P("Les cinq objectifs opérationnels de la note conceptuelle sont traduits en résultats (R1 à R5), complétés par un résultat transversal de renforcement des capacités et d’appropriation (R6)."),
  H2("5.3 Résultats attendus et activités"),
];
const R = [
  ["R1 — Les missions d’inspection de la zone pilote sont dématérialisées à 100 % grâce à une application mobile hors-ligne générant des rapports sécurisés", [
    "A1.1 Atelier de cadrage avec les inspecteurs et chefs de zone ; inventaire et validation des fiches officielles (C1, C2, contrôle administratif, contrôle financier, visite de classe)",
    "A1.2 Numérisation des grilles : barèmes, calcul automatique des scores et des mentions",
    "A1.3 Développement de l’application mobile (Flutter, stockage local chiffré SQLite/Drift, synchronisation différentielle, GPS, photos horodatées, signature électronique)",
    "A1.4 Génération instantanée du rapport officiel PDF et transmission au chef d’établissement et au bureau de zone",
    "A1.5 Acquisition, configuration et sécurisation des tablettes durcies, étuis et batteries externes",
    "A1.6 Tests bêta en conditions réelles et corrections",
  ]],
  ["R2 — Une carte scolaire numérique (SIG) actualisée cartographie les écoles pilotes, leurs effectifs et l’état de leurs infrastructures", [
    "A2.1 Conception du modèle de données géospatial (PostgreSQL/PostGIS) et de la fiche école",
    "A2.2 Recensement et géolocalisation de 30 à 50 écoles pilotes (coordonnées, effectifs filles/garçons, enseignants, infrastructures, photos)",
    "A2.3 Développement de la carte interactive web (filtres : régime de gestion, effectifs, ratio élèves/enseignant, besoins en réhabilitation, date de dernière inspection)",
  ]],
  ["R3 — La gestion administrative des enseignants et des actes officiels est sécurisée par un registre numérique unique et des documents authentifiables par QR Code", [
    "A3.1 Création du dossier numérique unique du personnel (identifiants SECOPE, qualifications, affectations, mutations, cotations, présences) et reprise des données existantes",
    "A3.2 Circuits de validation dématérialisés (mutations, congés, ordres de mission, rapports disciplinaires) avec traçabilité des validations",
    "A3.3 Émission d’actes officiels avec QR Code et empreinte numérique ; portail public de vérification d’authenticité",
  ]],
  ["R4 — Le suivi pédagogique est optimisé par la centralisation des évaluations standardisées et l’analyse automatisée des performances", [
    "A4.1 Mise en place de la banque d’items et ateliers de production avec les inspecteurs (par niveau, filière, discipline)",
    "A4.2 Module de saisie décentralisée et d’import (Excel/CSV) des résultats des évaluations de zone",
    "A4.3 Tableaux de diagnostic (réussite par école, matière, compétence), alertes ciblées et élaboration de plans de remédiation",
  ]],
  ["R5 — Un cockpit décisionnel et un mécanisme de veille et d’alerte rapide renforcent la réactivité et la redevabilité des autorités éducatives", [
    "A5.1 Développement du tableau de bord exécutif (couverture des inspections, effectifs filles/garçons, abandon, avancement des programmes)",
    "A5.2 Guichet d’alerte (application + passerelle SMS/WhatsApp) avec système de tickets et procédures opérationnelles standard de traitement",
  ]],
  ["R6 — Les capacités des acteurs sont renforcées et le système est approprié par l’administration éducative", [
    "A6.1 Signature d’un protocole d’accord avec la sous-division et l’IPP ; mise en place du comité de pilotage",
    "A6.2 Formation pratique des inspecteurs, des agents administratifs et des chefs d’établissement",
    "A6.3 Formation et certification de points focaux informatiques (support de premier niveau)",
    "A6.4 Atelier de restitution avec les autorités et les bailleurs ; plan de passage à l’échelle provinciale",
  ]],
];
for (const [res, acts] of R) {
  objectifs.push(P(res, { run: { bold: true, color: INK }, before: 160, after: 60, align: AlignmentType.LEFT }));
  objectifs.push(...bullets(acts));
}
objectifs.push(
  H2("5.4 Architecture fonctionnelle : les quatre piliers"),
  table(["Pilier", "Utilisateurs", "Fonctions clés"], [
    ["1. Terrain — Inspection mobile et carte scolaire (SIG)", "Inspecteurs itinérants, planificateurs", ["- Grilles d’inspection numériques avec calcul automatique", "- Mode hors-ligne intégral et synchronisation automatique", "- GPS, photos horodatées, signature du chef d’établissement", "- Rapport PDF instantané ; carte dynamique des écoles"]],
    ["2. Administratif — RH et actes sécurisés", "Chef de sous-division, secrétariat, chefs d’établissement", ["- Dossier numérique unique du personnel", "- Circuits de validation dématérialisés", "- Actes officiels authentifiables par QR Code"]],
    ["3. Pédagogique — Évaluations et remédiation", "Pools d’inspection primaire et secondaire", ["- Banque d’items et conception d’épreuves", "- Saisie et import des résultats", "- Diagnostic automatisé et alertes de remédiation"]],
    ["4. Gouvernance — Cockpit et veille", "IPP, chef de sous-division, partenaires", ["- Tableau de bord exécutif (KPI)", "- Guichet d’alerte rapide avec tickets de suivi"]],
  ], [2700, 2300, W - 5000], { firstBold: true, band: true }),
  H2("5.5 Architecture technique et sécurité"),
  table(["Composant", "Choix technologique", "Justification"], [
    ["Application mobile inspecteurs", "Flutter (Android / iOS) + SQLite (Drift)", "Performance native sur tablettes d’entrée et de milieu de gamme, stockage local robuste, synchronisation différentielle"],
    ["Portail web et tableau de bord", "Next.js (React) + TypeScript + Tailwind CSS", "Interface rapide, accessible depuis les bureaux de zone même en faible débit"],
    ["API et backend", "Node.js (NestJS) ou Python (Django REST)", "Architecture modulaire, gestion fine des rôles (RBAC), traitements asynchrones"],
    ["Base de données et SIG", "PostgreSQL + PostGIS", "Fiabilité transactionnelle, requêtes géospatiales natives"],
    ["Documents sécurisés", "Moteur PDF serveur + signature numérique + QR Code", "Rapports officiels instantanés avec empreinte infalsifiable"],
    ["Hébergement et sauvegarde", "Serveur cloud sécurisé + sauvegardes quotidiennes", "Haute disponibilité ; chiffrement HTTPS/TLS et AES-256 au repos"],
  ], [2600, 3000, W - 5600], { firstBold: true, band: true }),
);

// ------------------------------------------------------------------ Cadre logique (paysage)
const CL = [3300, 4300, 3000, WL - 10600];
const cadre = [
  H1("6. Cadre logique"),
  P("Les valeurs de référence marquées « étude de base » seront mesurées au mois 1 ; les cibles s’entendent à la fin du mois 6, sauf mention contraire.", { run: { size: 20, color: GREY } }),
  table(["Logique d’intervention", "Indicateurs objectivement vérifiables (référence → cible)", "Sources de vérification", "Hypothèses / risques"], [
    { group: "OBJECTIF GÉNÉRAL (impact)" },
    ["Contribuer à l’amélioration de la qualité de l’enseignement et de la gouvernance scolaire au Sud-Kivu par la numérisation intégrée des services des zones éducationnelles", ["- IG1 : taux de couverture annuel des inspections dans la sous-division pilote (étude de base → +30 points à 12 mois)", "- IG2 : % d’écoles pilotes ayant reçu un appui pédagogique ciblé dont les résultats aux évaluations de zone progressent (cible : ≥ 60 % à 12–24 mois)"], ["- Rapports annuels de la sous-division et de l’IPP", "- Base de données EDU-CONTROL", "- Annuaire statistique provincial"], ["- Le contexte sécuritaire permet l’accès à la majorité des écoles", "- Les politiques éducatives maintiennent la priorité à la qualité et à la gratuité"]],
    { group: "OBJECTIF SPÉCIFIQUE (effet)" },
    ["Les bureaux de la zone éducationnelle pilote pilotent l’inspection, la planification, l’administration du personnel et le suivi pédagogique de 30 à 50 écoles au moyen d’un système numérique intégré, fiable et sécurisé", ["- OS1 : délai moyen entre la visite d’inspection et la réception du rapport par l’école (étude de base → ≤ 48 h)", "- OS2 : % des missions d’inspection de la zone pilote réalisées et rapportées via l’application (0 % → 100 % au M6)", "- OS3 : temps moyen consacré par un inspecteur à la rédaction et à la compilation des rapports (étude de base → −70 %)", "- OS4 : % des décideurs déclarant utiliser les données du système pour au moins une décision (0 → ≥ 80 %)"], ["- Journaux horodatés de la plateforme", "- Étude de base et évaluation finale (chronométrage, enquête)", "- Procès-verbaux du comité de pilotage"], ["- Le protocole d’accord est signé et respecté par les autorités", "- Le personnel formé reste en poste pendant le pilote", "- Connexion disponible au moins périodiquement au bureau de zone"]],
    { group: "RÉSULTATS (produits)" },
    ["R1 — Les missions d’inspection de la zone pilote sont dématérialisées grâce à une application mobile hors-ligne", ["- 1.1 Nombre de grilles officielles numérisées et validées (0 → 5)", "- 1.2 Nombre d’inspecteurs équipés et utilisant l’application, par sexe (0 → {{nombre d’inspecteurs pilotes}})", "- 1.3 Nombre de rapports d’inspection numériques générés (0 → ≥ 1 par école pilote)", "- 1.4 % des rapports synchronisés sans perte de données (→ ≥ 98 %)"], ["- Fiches validées signées par l’IPP", "- Liste de remise des équipements", "- Statistiques de la plateforme"], ["- Les autorités valident les versions numériques des fiches", "- Les équipements sont livrés dans les délais"]],
    ["R2 — Une carte scolaire numérique (SIG) actualisée cartographie les écoles pilotes", ["- 2.1 Nombre d’écoles recensées et géolocalisées avec fiche complète (0 → 30 à 50)", "- 2.2 % des fiches d’écoles mises à jour depuis moins de 3 mois (→ 100 % au M6)", "- 2.3 Carte interactive en ligne accessible aux décideurs (non → oui)"], ["- Base SIG", "- Rapport de recensement", "- Démonstration en comité de pilotage"], ["- Les écoles pilotes sont accessibles physiquement", "- Les chefs d’établissement coopèrent"]],
    ["R3 — La gestion RH et les actes officiels sont sécurisés par un registre numérique et des QR Codes", ["- 3.1 % des enseignants et directeurs des écoles pilotes disposant d’un dossier numérique (0 → ≥ 90 %)", "- 3.2 Nombre d’actes officiels émis avec QR Code (0 → ≥ 300)", "- 3.3 Délai moyen de traitement d’une demande administrative (étude de base → −50 %)", "- 3.4 Nombre de vérifications d’authenticité effectuées sur le portail (suivi)"], ["- Registre numérique", "- Journal des actes émis et des vérifications", "- Enquête utilisateurs"], ["- Les données SECOPE et les dossiers existants sont accessibles", "- Les autorités reconnaissent la valeur probante des actes QR"]],
    ["R4 — Le suivi pédagogique est optimisé par les évaluations standardisées et l’analyse automatisée", ["- 4.1 Nombre d’items validés dans la banque (0 → ≥ 500)", "- 4.2 Nombre d’évaluations de zone compilées via la plateforme (0 → ≥ 1)", "- 4.3 % des écoles pilotes dont les résultats sont saisis dans les 7 jours (→ ≥ 90 %)", "- 4.4 Nombre de plans de remédiation ciblés élaborés (0 → ≥ 10)"], ["- Banque d’items", "- Rapports de diagnostic", "- Plans de remédiation"], ["- Le calendrier scolaire permet une évaluation de zone pendant le pilote"]],
    ["R5 — Un cockpit décisionnel et un mécanisme d’alerte rapide sont opérationnels", ["- 5.1 Tableau de bord présentant au moins 10 KPI actualisés (non → oui)", "- 5.2 Guichet d’alerte opérationnel sur l’application et SMS/WhatsApp (non → oui)", "- 5.3 % des alertes urgentes prises en charge dans les 72 h (→ ≥ 80 %)"], ["- Tableau de bord", "- Registre des tickets", "- Rapports mensuels"], ["- Les autorités désignent des responsables du traitement des alertes"]],
    ["R6 — Les capacités des acteurs sont renforcées et le système est approprié par l’administration", ["- 6.1 Nombre de personnes formées, par catégorie et par sexe (0 → {{cible}} ; ≥ 30 % de femmes)", "- 6.2 % des personnes formées atteignant le seuil de maîtrise au post-test (→ ≥ 80 %)", "- 6.3 Protocole d’accord signé (non → oui au M1)", "- 6.4 Nombre de points focaux informatiques certifiés (0 → ≥ 4)", "- 6.5 Taux de satisfaction des utilisateurs (→ ≥ 75 %)"], ["- Listes de présence, pré/post-tests", "- MoU signé", "- Enquête de satisfaction"], ["- Disponibilité des participants", "- Engagement de l’administration à intégrer l’outil dans ses procédures"]],
    { group: "ACTIVITÉS PRINCIPALES" },
    [["A1.1 à A1.6 — Inspection mobile", "A2.1 à A2.3 — Carte scolaire", "A3.1 à A3.3 — RH et QR Code", "A4.1 à A4.3 — Pédagogie", "A5.1 à A5.2 — Cockpit et alerte", "A6.1 à A6.4 — Capacités et appropriation"], ["Moyens :", "- Équipe projet (section 12)", "- Équipements terrain et infrastructure cloud", "- Ateliers et formations"], ["Coûts : voir budget (section 14)", "Total : {{montant}}"], ["Préconditions :", "- Accord de principe des autorités éducatives", "- Financement acquis"]],
  ], CL, { size: 17 }),
];

const chrono = [
  H1("7. Chronogramme des activités"),
  gantt([
    { group: "Phase 1 — Cadrage et conception" },
    ["A6.1", "Protocole d’accord et comité de pilotage", [1], "Coordinateur"],
    ["M.1", "Étude de base (MEAL)", [1], "Chargé·e MEAL"],
    ["A1.1", "Atelier de cadrage, inventaire des fiches officielles", [1], "Chef de projet technique"],
    ["A1.2", "Numérisation des grilles et maquettes UI/UX", [1, 2], "Chef de projet technique"],
    { group: "Phase 2 — Développement du noyau" },
    ["A1.3–A1.4", "Application mobile hors-ligne et rapports PDF", [2, 3], "Développeurs"],
    ["A2.1, A2.3", "Modèle SIG et carte interactive", [2, 3], "Spécialiste SIG"],
    ["A3.1–A3.3", "Registre du personnel, circuits, QR Code", [2, 3], "Développeurs"],
    ["A4.1–A4.2", "Banque d’items, saisie et import des résultats", [3, 4], "Développeurs, inspecteurs"],
    ["A5.1–A5.2", "Cockpit et guichet d’alerte", [3, 4], "Développeurs"],
    ["A1.5", "Acquisition et configuration des équipements", [2, 3], "Logisticien"],
    ["A1.6", "Tests bêta en conditions réelles", [3], "Équipe technique"],
    ["M.2", "Revue à mi-parcours", [3], "Chargé·e MEAL"],
    { group: "Phase 3 — Enrôlement et formation" },
    ["A2.2", "Recensement et géolocalisation de 30–50 écoles", [4], "Spécialiste SIG"],
    ["A6.2", "Formation des inspecteurs, agents et chefs d’établissement", [4], "Formateur"],
    ["A6.3", "Formation des points focaux informatiques", [4, 5], "Chef de projet technique"],
    { group: "Phase 4 — Déploiement pilote" },
    ["—", "Missions d’inspection numériques et support terrain", [5, 6], "Inspecteurs, équipe"],
    ["A4.3", "Évaluation de zone, diagnostic et remédiation", [5, 6], "Pools d’inspection"],
    { group: "Phase 5 — Évaluation et extension" },
    ["M.3", "Évaluation finale", [6], "Évaluateur·rice"],
    ["A6.4", "Atelier de restitution et plan de passage à l’échelle", [6], "Coordinateur"],
    { group: "Transversal" },
    ["M.4", "Suivi mensuel, DQA, mécanisme de plaintes, rapportage", [1, 2, 3, 4, 5, 6], "Chargé·e MEAL"],
  ], [1, 2, 3, 4, 5, 6], [1300, 6670, 720, 720, 720, 720, 720, 720, 2280]),
];

// ------------------------------------------------------------------ Plan de suivi (paysage)
const PMP = [1900, 3700, 2900, 1500, 1800, WL - 11800];
const meal_plan = [
  H2("9.2 Plan de suivi des indicateurs"),
  table(["Indicateur", "Définition / méthode de calcul", "Outil / source", "Fréquence", "Responsable", "Désagrégation"], [
    ["OS1 Délai de rapport", "Moyenne (en heures) entre l’horodatage de fin de visite et l’accusé de réception du rapport par l’école", "Journaux de la plateforme", "Mensuelle", "Chargé·e MEAL", "Type d’inspection, niveau"],
    ["OS2 Missions numériques", "Missions rapportées via l’application / missions planifiées × 100", "Plateforme, plan d’inspection", "Mensuelle", "Chargé·e MEAL", "Inspecteur, sexe"],
    ["OS3 Temps de rédaction", "Temps moyen déclaré et chronométré par rapport, comparé à l’étude de base", "Étude de base, enquête finale", "M1, M6", "Chargé·e MEAL", "Sexe de l’inspecteur"],
    ["OS4 Usage décisionnel", "% de décideurs citant au moins une décision fondée sur les données du système", "Entretiens (KII)", "M3, M6", "Évaluateur·rice", "Fonction"],
    ["1.3 Rapports générés", "Nombre de rapports PDF validés", "Plateforme", "Mensuelle", "Chef de projet technique", "École, type"],
    ["1.4 Intégrité de synchronisation", "Rapports synchronisés sans erreur / rapports créés × 100", "Journaux de synchronisation", "Hebdomadaire", "Chef de projet technique", "—"],
    ["2.1 Écoles géolocalisées", "Écoles avec coordonnées GPS et fiche complète", "Base SIG", "Mensuelle", "Spécialiste SIG", "Régime de gestion, niveau"],
    ["3.2 Actes QR émis", "Nombre d’actes émis avec QR Code", "Journal des actes", "Mensuelle", "Chef de projet technique", "Type d’acte"],
    ["3.3 Délai administratif", "Délai moyen entre dépôt et décision d’une demande", "Circuits de validation", "Mensuelle", "Chargé·e MEAL", "Type de demande, sexe"],
    ["4.3 Saisie des résultats", "Écoles ayant saisi leurs résultats dans les 7 jours / écoles évaluées × 100", "Module pédagogique", "Par évaluation", "Chef de pool", "Niveau, régime"],
    ["5.3 Alertes traitées", "Alertes urgentes prises en charge en moins de 72 h / alertes urgentes × 100", "Registre des tickets", "Mensuelle", "Chargé·e MEAL", "Type d’alerte, zone"],
    ["6.1–6.2 Formation", "Nombre de formés ; % atteignant ≥ 70 % au post-test", "Listes de présence, pré/post-tests", "Par session", "Formateur", "Catégorie, sexe"],
    ["6.5 Satisfaction", "% d’utilisateurs satisfaits ou très satisfaits", "Enquête (KoboToolbox)", "M3, M6", "Chargé·e MEAL", "Catégorie, sexe"],
  ], PMP, { firstBold: true, band: true, size: 17 }),
];

const meal = [
  H1("8. Bénéficiaires"),
  table(["Catégorie", "Nombre", "dont femmes", "Nature du bénéfice"], [
    { group: "Bénéficiaires directs" },
    ["Inspecteurs scolaires et chefs de pool", "{{!à compléter}}", "{{!à compléter}}", "Équipement, formation, réduction de 70 % du temps de rédaction et de compilation"],
    ["Chef de sous-division et agents administratifs", "{{!à compléter}}", "{{!à compléter}}", "Statistiques fiables, réduction des délais de traitement des dossiers"],
    ["Chefs d’établissement des écoles pilotes", "30 à 50", "{{!à compléter}}", "Rapports et recommandations immédiats, remontées statistiques simplifiées"],
    ["Points focaux informatiques", "≥ 4", "≥ 2", "Compétences de support de premier niveau"],
    { group: "Bénéficiaires indirects" },
    ["Enseignants des écoles pilotes", "{{!à compléter}}", "{{!à compléter}}", "Dossier sécurisé, actes authentifiables, appui pédagogique ciblé"],
    ["Élèves des écoles pilotes", "{{!à compléter}}", "{{!à compléter}}", "Encadrement pédagogique plus régulier et ciblé"],
    ["Parents d’élèves", "{{!à compléter}}", "—", "Transparence dans la délivrance des actes scolaires"],
    ["PTF, cluster Éducation, autorités provinciales", "—", "—", "Cartographie fiable pour orienter les financements"],
  ], [3300, 1400, 1400, W - 6100], { band: true, center: [1, 2] }),
  P("Critères de sélection des écoles pilotes : appartenance à la sous-division pilote, représentativité des régimes de gestion (écoles publiques non conventionnées, conventionnées catholiques, protestantes, kimbanguistes, islamiques, privées), équilibre urbain/périurbain/rural, accessibilité sécuritaire et engagement du chef d’établissement.", { before: 120 }),

  H1("9. Dispositif de suivi, évaluation, redevabilité et apprentissage (MEAL)"),
  H2("9.1 Principes et organisation"),
  P("Le dispositif MEAL est placé sous la responsabilité d’un·e chargé·e MEAL rattaché·e au coordinateur du projet. Il tire parti de la plateforme elle-même : une grande partie des indicateurs (délais, volumes, synchronisation, alertes) est produite automatiquement par les journaux horodatés du système, ce qui réduit la charge de collecte et limite les erreurs. Ces données sont complétées par des enquêtes structurées (KoboToolbox), des entretiens avec des informateurs clés et des groupes de discussion."),
  ...bullets([
    "**Étude de base (M1)** : chronométrage des processus actuels (délai de transmission des rapports, temps de rédaction, délais administratifs), inventaire des écoles et des équipements, enquête de compétences numériques.",
    "**Suivi continu** : tableau de bord MEAL mis à jour chaque mois, réunions mensuelles de revue avec l’équipe et la sous-division.",
    "**Revue à mi-parcours (M3)** : revue interne participative des progrès, des risques et des ajustements nécessaires.",
    "**Évaluation finale (M6)** : selon les critères du CAD-OCDE (pertinence, cohérence, efficacité, efficience, impact, durabilité), conduite par un·e évaluateur·rice {{interne ou externe, selon les exigences du bailleur}}.",
  ]),
];

const meal2 = [
  H2("9.3 Qualité des données"),
  ...bullets([
    "Contrôles automatiques à la saisie dans l’application (champs obligatoires, plages de valeurs, cohérence GPS, horodatage non modifiable).",
    "Évaluation de la qualité des données (DQA) à M3 et M6 sur un échantillon de rapports : validité, fiabilité, ponctualité, précision et intégrité.",
    "Vérifications croisées terrain par le chargé MEAL sur au moins 10 % des écoles pilotes.",
    "Désagrégation systématique par sexe, niveau, régime de gestion et zone.",
  ]),
  H2("9.4 Redevabilité et mécanisme de plaintes et de retour d’information"),
  P("Le projet informe toutes les parties prenantes de ses objectifs, de ses activités, de leurs droits et des moyens de faire entendre leur voix. Le mécanisme de plaintes et de retour d’information est accessible, confidentiel et gratuit :"),
  table(["Élément", "Dispositif"], [
    ["Canaux", ["- Numéro WhatsApp / SMS dédié : {{numéro}}", "- Formulaire intégré à l’application et au portail web", "- Boîte à suggestions au bureau de la sous-division", "- Adresse électronique : gevapomeasbl@gmail.com", "- Échanges directs lors des visites de suivi"]],
    ["Catégories", "Demande d’information, suggestion, plainte non sensible, plainte sensible (fraude, abus, exploitation ou harcèlement sexuels, violation de données)"],
    ["Délais de traitement", "Accusé de réception sous 48 h ; réponse aux plaintes non sensibles sous 7 jours ; plaintes sensibles transmises au point focal PSEA / antifraude sous 24 h et traitées de façon confidentielle"],
    ["Registre et analyse", "Registre confidentiel, analyse mensuelle des tendances, retour d’information aux plaignants et ajustements documentés"],
  ], [2600, W - 2600], { firstBold: true, firstFill: PALE }),
  H2("9.5 Apprentissage"),
  ...bullets([
    "Réunions mensuelles de réflexion (« pause and reflect ») avec l’équipe et les points focaux.",
    "Journal des leçons apprises alimenté tout au long du pilote ; note de capitalisation en fin de projet.",
    "Partage des résultats avec le cluster Éducation, les autorités et les PTF lors de l’atelier de restitution.",
    "Utilisation des résultats pour ajuster le produit (cycles de mise à jour) et préparer le passage à l’échelle.",
  ]),
  H2("9.6 Rapportage"),
  table(["Rapport", "Fréquence", "Destinataire"], [
    ["Rapport de suivi interne et tableau de bord MEAL", "Mensuelle", "Coordination GEVAPOM, comité de pilotage"],
    ["Rapport narratif et financier intermédiaire", "{{selon exigences du bailleur}}", "{{nom du bailleur}}"],
    ["Rapport d’étude de base", "M1", "Bailleur, comité de pilotage"],
    ["Rapport de revue à mi-parcours", "M3", "Bailleur, comité de pilotage"],
    ["Rapport final narratif et financier, rapport d’évaluation", "Fin M6 + {{délai fixé par le bailleur}}", "{{nom du bailleur}}, autorités éducatives"],
  ], [4400, 2300, W - 6700], { band: true }),
  H2("9.7 Protection des données"),
  P("Le système traite des données personnelles (personnel enseignant, élèves, signalements). GEVAPOM applique les principes de minimisation, de finalité et de consentement éclairé, conformément au cadre légal congolais (notamment le Code du numérique) : chiffrement des données en transit (TLS) et au repos (AES-256), contrôle d’accès par rôles, journal d’audit des consultations et modifications, sauvegardes quotidiennes, anonymisation des données publiées, protection de l’identité des émetteurs d’alertes sensibles et politique de conservation documentée. La propriété des données revient à l’administration éducative."),
];

const risques = [
  H1("10. Analyse et gestion des risques"),
  table(["Risque", "Probabilité", "Impact", "Mesures d’atténuation"], [
    ["Dégradation du contexte sécuritaire limitant l’accès aux écoles", "Élevée", "Élevé", "Analyse sécuritaire continue ; sélection d’écoles accessibles ; mode hors-ligne ; flexibilité du calendrier ; protocoles de sécurité du personnel"],
    ["Changements administratifs ou institutionnels dans la zone pilote", "Moyenne", "Élevé", "MoU signé ; implication de l’IPP ; comité de pilotage élargi ; documentation des procédures {{adapter selon le contexte administratif actuel}}"],
    ["Faible connectivité et coupures d’électricité", "Élevée", "Moyen", "Architecture hors-ligne ; synchronisation différentielle ; batteries externes ; kit internet du bureau de zone ; application légère"],
    ["Résistance au changement des utilisateurs", "Moyenne", "Élevé", "Co-conception avec les inspecteurs ; formation pratique ; accompagnement terrain ; valorisation des premiers utilisateurs"],
    ["Rotation ou mutation du personnel formé", "Moyenne", "Moyen", "Points focaux internes ; tutoriels vidéo ; guide utilisateur ; formation de formateurs"],
    ["Vol ou perte de tablettes", "Moyenne", "Moyen", "Données chiffrées ; effacement à distance ; registre d’équipements ; décharges signées ; assurance"],
    ["Atteinte à la sécurité des données ou cyberattaque", "Faible", "Élevé", "Chiffrement, RBAC, journalisation, sauvegardes, tests de sécurité avant le déploiement"],
    ["Retard d’approvisionnement en équipements", "Moyenne", "Moyen", "Commandes lancées dès le M1 ; fournisseurs présélectionnés ; prototypage sur appareils existants"],
    ["Fraude ou mauvaise gestion des ressources", "Faible", "Élevé", "Manuel de procédures administratives et financières, politique antifraude, double signature, audits"],
  ], [3300, 1300, 1200, W - 5800], { firstBold: true, band: true, center: [1, 2] }),
];

const transversal = [
  H1("11. Thèmes transversaux"),
  H2("11.1 Genre et inclusion"),
  ...bullets([
    "Objectif d’au moins 30 % de femmes parmi les personnes formées ; encouragement des inspectrices et directrices à devenir points focaux.",
    "Indicateurs du système désagrégés par sexe (effectifs filles/garçons, abandon scolaire, personnel) pour éclairer les décisions favorables à la scolarisation des filles.",
    "Horaires et lieux de formation adaptés aux contraintes des participantes.",
    "Interfaces simples, en français, utilisables par des personnes peu familiarisées avec le numérique.",
  ]),
  H2("11.2 Protection, PSEA et conduite éthique"),
  P("Tout le personnel et les consultants signent le code de conduite de GEVAPOM et sa politique de protection contre l’exploitation, les abus et le harcèlement sexuels. Un point focal PSEA est désigné ; les signalements sont traités de façon confidentielle et référés aux services compétents. Le projet applique le principe « ne pas nuire » : les informations sensibles liées à l’insécurité sont protégées et aucune donnée permettant d’identifier un émetteur d’alerte n’est diffusée."),
  H2("11.3 Environnement"),
  P("Choix d’équipements durables et économes en énergie, recharge par batteries externes et solutions solaires lorsque c’est possible, réduction de la consommation de papier, et plan de gestion des déchets électroniques en fin de vie des équipements."),
];

const gestion = [
  H1("12. Organisation et gestion du projet"),
  table(["Poste", "Temps", "Rôle principal"], [
    ["Coordinateur du projet", "{{!à compléter}}", "Pilotage général, relations institutionnelles, rapportage au bailleur"],
    ["Chef de projet technique / architecte logiciel", "100 %", "Architecture, qualité, sécurité, coordination de l’équipe de développement"],
    ["Développeurs mobile et web (2)", "100 %", "Application Flutter, portail Next.js, API, intégrations"],
    ["Spécialiste SIG", "{{!à compléter}}", "Modèle géospatial, recensement, carte interactive"],
    ["Chargé·e MEAL", "{{!à compléter}}", "Étude de base, suivi, qualité des données, mécanisme de plaintes, évaluation"],
    ["Formateur·rice / chargé·e de déploiement", "{{!à compléter}}", "Formation, accompagnement terrain, support"],
    ["Administrateur·rice financier·ère", "{{!à compléter}}", "Gestion financière, conformité aux règles du bailleur"],
    ["Logisticien·ne", "{{!à compléter}}", "Achats, équipements, déplacements"],
  ], [3800, 1300, W - 5100], { firstBold: true, band: true, center: [1] }),
  P("**Comité de pilotage** : il réunit chaque mois l’IPP ou son représentant, le chef de sous-division, un représentant des chefs de pool, un représentant des chefs d’établissement, GEVAPOM et, s’il le souhaite, le bailleur. Il valide les orientations, suit l’avancement et arbitre les ajustements.", { before: 160 }),
  P("**Gestion financière** : GEVAPOM applique son manuel de procédures administratives et financières (séparation des tâches, double signature, mise en concurrence au-delà des seuils, pièces justificatives, rapprochements bancaires mensuels) et se conforme aux règles d’éligibilité de {{nom du bailleur}}."),
];

const durabilite = [
  H1("13. Durabilité et stratégie de sortie"),
  table(["Dimension", "Mesures"], [
    ["Institutionnelle", "Protocole d’accord avec la sous-division et l’IPP pour intégrer l’outil dans les procédures officielles ; propriété des données à l’administration"],
    ["Technique", "Transfert de compétences à des points focaux informatiques ; documentation complète ; architecture ouverte et standard ; code source et accès remis à l’administration"],
    ["Financière", "Modèle hybride : investissement initial financé par les partenaires, relayé par une contribution institutionnelle annuelle modique couvrant l’hébergement, la maintenance évolutive et la formation continue assurées par GEVAPOM"],
    ["Sociale", "Bénéfices concrets et rapides pour les utilisateurs (gain de temps, reconnaissance), qui favorisent l’adoption durable"],
    ["Passage à l’échelle", "Plan d’extension provinciale élaboré au M6 sur la base des résultats de l’évaluation"],
  ], [2400, W - 2400], { firstBold: true, firstFill: PALE }),
];

const BUD = [2700, 2600, 800, 800, 1369, W - 8269];
const budget = [
  H1("14. Budget prévisionnel (structure)"),
  box([P("Les montants sont à compléter selon les coûts actualisés et les règles du bailleur (devise, taux de coûts indirects, plafonds, cofinancement).", { run: { color: RED, bold: true, size: 20 }, after: 0 })], { fill: RED_BG, color: RED }),
  spacer(),
  table(["Rubrique", "Description", "Unité", "Qté", "Coût unitaire", "Total"], [
    { group: "1. Ressources humaines" },
    ["Équipe projet (8 postes)", "Voir section 12", "mois", "6", "{{!à compléter}}", "{{!à compléter}}"],
    { group: "2. Ingénierie logicielle et infrastructure" },
    ["Hébergement cloud sécurisé", "Serveur, sauvegardes, nom de domaine, certificats", "mois", "12", "{{!à compléter}}", "{{!à compléter}}"],
    ["Passerelle SMS / WhatsApp", "Abonnement et crédits de messages", "forfait", "1", "{{!à compléter}}", "{{!à compléter}}"],
    ["Tests de sécurité", "Audit et test d’intrusion avant déploiement", "forfait", "1", "{{!à compléter}}", "{{!à compléter}}"],
    { group: "3. Équipements terrain" },
    ["Tablettes durcies avec étui", "Pour les inspecteurs itinérants", "unité", "{{!à compléter}}", "{{!à compléter}}", "{{!à compléter}}"],
    ["Batteries externes (powerbanks)", "Autonomie en zone rurale", "unité", "{{!à compléter}}", "{{!à compléter}}", "{{!à compléter}}"],
    ["Kit d’accès internet du bureau de zone", "Routeur 4G / Starlink et abonnement", "kit", "1", "{{!à compléter}}", "{{!à compléter}}"],
    ["Ordinateurs du bureau de zone", "Cockpit, administration", "unité", "{{!à compléter}}", "{{!à compléter}}", "{{!à compléter}}"],
    { group: "4. Renforcement des capacités" },
    ["Atelier de cadrage", "Inspecteurs et chefs de zone", "atelier", "1", "{{!à compléter}}", "{{!à compléter}}"],
    ["Formations des utilisateurs", "Inspecteurs, agents, chefs d’établissement", "session", "{{!à compléter}}", "{{!à compléter}}", "{{!à compléter}}"],
    ["Formation des points focaux", "Support de premier niveau", "session", "1", "{{!à compléter}}", "{{!à compléter}}"],
    ["Atelier de restitution", "Autorités et bailleurs", "atelier", "1", "{{!à compléter}}", "{{!à compléter}}"],
    { group: "5. Recensement et déplacements terrain" },
    ["Recensement des écoles pilotes", "Transport, carburant, frais de mission", "école", "30–50", "{{!à compléter}}", "{{!à compléter}}"],
    ["Support terrain pendant le pilote", "Visites d’accompagnement", "mois", "2", "{{!à compléter}}", "{{!à compléter}}"],
    { group: "6. Suivi, évaluation, redevabilité et apprentissage" },
    ["Étude de base, revue, évaluation finale", "Collecte, analyse, rapports", "forfait", "1", "{{!à compléter}}", "{{!à compléter}}"],
    ["Mécanisme de plaintes et DQA", "Ligne dédiée, vérifications terrain", "forfait", "1", "{{!à compléter}}", "{{!à compléter}}"],
    { group: "7. Visibilité et communication" },
    ["Supports de visibilité", "Selon la charte de {{nom du bailleur}}", "forfait", "1", "{{!à compléter}}", "{{!à compléter}}"],
    { group: "8. Coûts de fonctionnement et indirects" },
    ["Frais administratifs", "Bureau, communication, frais bancaires, audit", "%", "{{!à compléter}}", "—", "{{!à compléter}}"],
    ["Imprévus", "Réserve pour aléas", "%", "{{!à compléter}}", "—", "{{!à compléter}}"],
    { group: "TOTAL GÉNÉRAL : {{montant}} — dont sollicité auprès du bailleur : {{montant}} — contribution de GEVAPOM : {{montant}}", fill: "FFE7B3" },
  ], BUD, { size: 17, center: [2, 3] }),
];

const visibilite = [
  H1("15. Visibilité et communication"),
  P("Le soutien de {{nom du bailleur}} sera mentionné sur tous les supports du projet : écran de démarrage et page « À propos » de l’application, portail web, rapports PDF officiels, supports de formation, banderoles des ateliers et publications sur le site et les réseaux de GEVAPOM, dans le respect de la charte de visibilité du bailleur. Une courte vidéo et une note de capitalisation présenteront les résultats du pilote."),
  H1("16. Annexes"),
  ...numbered([
    "Statuts, règlement d’ordre intérieur et documents d’enregistrement de GEVAPOM ASBL",
    "Autorisation de fonctionnement et F.92",
    "Contrats, protocoles et certificats d’achèvement signés avec les bailleurs précédents",
    "Code de conduite, politique antifraude, politique genre et politique PSEA",
    "Budget détaillé (format du bailleur) — {{à joindre}}",
    "Lettres d’appui de la sous-division et de l’IPP — {{à obtenir}}",
    "CV du personnel clé — {{à joindre}}",
    "Maquettes de l’application et modèles de fiches numériques",
  ]),
  spacer(240),
  table(["Pour GEVAPOM ASBL", "Pour {{nom du bailleur}}"], [
    [["Nom : Olivier Missy Bivunga", "Fonction : Coordinateur", "", "Signature et cachet :", "", "", "Date : ……/……/…………"], ["Nom : {{nom}}", "Fonction : {{fonction}}", "", "Signature et cachet :", "", "", "Date : ……/……/…………"]],
  ], [W / 2, W / 2], { size: 20 }),
];

// ================================================================== Document
const portrait = { page: { size: { ...A4 }, margin: { top: 1300, bottom: 1134, left: MARGIN, right: MARGIN, header: 500, footer: 500 } } };
const landscape = { page: { size: { ...A4, orientation: PageOrientation.LANDSCAPE }, margin: { top: 1300, bottom: 1134, left: MARGIN, right: MARGIN, header: 500, footer: 500 } } };

const doc = new Document({
  creator: "GEVAPOM ASBL",
  title: "GEVAPOM EDU-CONTROL — Document de projet",
  description: "Proposition de projet : numérisation de l’inspection scolaire, de la carte éducative et de la gouvernance décentralisée",
  styles: {
    default: { document: { run: { font: FONT, size: 22, color: "1F2937" } } },
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 32, bold: true, color: BLUE },
        paragraph: { spacing: { before: 360, after: 160 }, keepNext: true, outlineLevel: 0,
          border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: AMBER, space: 4 } } } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 26, bold: true, color: INK },
        paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, outlineLevel: 1 } },
      { id: "Heading3", name: "Heading 3", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 22, bold: true, color: BLUE },
        paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 2 } },
    ],
  },
  numbering: { config: [
    { reference: "puces", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 500, hanging: 260 } }, run: { color: BLUE } } }] },
    { reference: "puces-tab", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 240, hanging: 200 } }, run: { color: BLUE } } }] },
    { reference: "num", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 500, hanging: 300 } } } }] },
  ] },
  features: { updateFields: true },
  sections: [
    { properties: { ...portrait, titlePage: true }, headers: { default: header, first: new Header({ children: [] }) }, footers: { default: footerFor(W), first: new Footer({ children: [] }) },
      children: [...cover, ...toc, ...sigles, ...resume, ...orga, ...contexte, ...parties, ...objectifs] },
    { properties: landscape, headers: { default: headerL }, footers: { default: footerFor(WL) }, children: [...cadre, ...chrono] },
    { properties: portrait, headers: { default: header }, footers: { default: footerFor(W) }, children: [...meal] },
    { properties: landscape, headers: { default: headerL }, footers: { default: footerFor(WL) }, children: [...meal_plan] },
    { properties: portrait, headers: { default: header }, footers: { default: footerFor(W) }, children: [...meal2, ...risques, ...transversal, ...gestion, ...durabilite, ...budget, ...visibilite] },
  ],
});

Packer.toBuffer(doc).then((buf) => { fs.writeFileSync(OUT, buf); console.log("ecrit", OUT); });
