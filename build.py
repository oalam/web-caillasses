#!/usr/bin/env python3
"""
Générateur de site statique pour 'Les Caillasses'
Convertit les fichiers Markdown de content/ et content/config.json en site statique dans dist/.
Sans dépendance externe (uniquement la bibliothèque standard Python 3).
"""

import base64
import json
import os
import re
import shutil
import sys

# Assure l'encodage UTF-8 de la console sous Windows
if sys.stdout and hasattr(sys.stdout, 'reconfigure'):
    try:
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass
if sys.stderr and hasattr(sys.stderr, 'reconfigure'):
    try:
        sys.stderr.reconfigure(encoding='utf-8', errors='replace')
    except Exception:
        pass


def encode_email_part(value):
    """Inverse et encode une partie d'adresse e-mail en base64 pour limiter la lecture par les robots."""
    if not value:
        return ''
    return base64.b64encode(value[::-1].encode('utf-8')).decode('ascii')


def populate_contact_fields(config, user_key, domain_key, out_prefix, fallback_user='', fallback_domain=''):
    """Encode une paire utilisateur/domaine dans config sous <out_prefix>_u, _d et _noscript."""
    user = str(config.get(user_key, '')).strip() or fallback_user
    domain = str(config.get(domain_key, '')).strip() or fallback_domain
    if user and domain:
        config[f'{out_prefix}_u'] = encode_email_part(user)
        config[f'{out_prefix}_d'] = encode_email_part(domain)
        config[f'{out_prefix}_noscript'] = f"{user} [arobase] {domain}"
    else:
        config[f'{out_prefix}_u'] = ''
        config[f'{out_prefix}_d'] = ''
        config[f'{out_prefix}_noscript'] = ''
    return user, domain


def load_config(content_dir):
    """Charge la configuration globale depuis content/config.json."""
    config_path = os.path.join(content_dir, 'config.json')
    if not os.path.exists(config_path):
        print(f"Avertissement : fichier de configuration introuvable à {config_path}")
        return {}
    with open(config_path, 'r', encoding='utf-8') as f:
        config = json.load(f)

    fallback_user = ''
    fallback_domain = ''
    if '@' in str(config.get('contact_email', '')):
        parts = str(config.get('contact_email', '')).strip().split('@', 1)
        fallback_user = parts[0].strip()
        fallback_domain = parts[1].strip()

    contact_user, contact_domain = populate_contact_fields(
        config, 'contact_user', 'contact_domain', 'contact', fallback_user, fallback_domain
    )
    populate_contact_fields(
        config, 'club_contact_user', 'club_contact_domain', 'club_contact', contact_user, contact_domain
    )

    return config


def apply_config(text, config):
    """Remplace les variables {{ config.<clé> }} par leur valeur dans config.json."""
    if not text:
        return text

    def repl(match):
        key = match.group(1).strip()
        return str(config.get(key, ''))

    return re.sub(r'\{\{\s*config\.([a-zA-Z0-9_]+)\s*\}\}', repl, text)


def parse_frontmatter(text):
    """Extrait le frontmatter YAML et le corps markdown."""
    frontmatter = {}
    content = text

    if text.startswith('---'):
        parts = text.split('---', 2)
        if len(parts) >= 3:
            raw_meta = parts[1].strip()
            content = parts[2].strip()
            for line in raw_meta.splitlines():
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                if ':' in line:
                    k, v = line.split(':', 1)
                    frontmatter[k.strip()] = v.strip().strip('"\'')

    return frontmatter, content


def parse_table_row(row_str):
    """Découpe une ligne de tableau Markdown '| a | b |' en liste de cellules."""
    s = row_str.strip()
    if s.startswith('|'):
        s = s[1:]
    if s.endswith('|'):
        s = s[:-1]
    return [cell.strip() for cell in s.split('|')]


def is_table_separator(row_str):
    """Vérifie si une ligne correspond à une ligne séparatrice de tableau Markdown."""
    s = row_str.strip()
    if '|' not in s:
        return False
    cells = parse_table_row(s)
    if not cells:
        return False
    return all(bool(re.match(r'^:?-{1,}:?$', c)) for c in cells)


def markdown_to_html(md_text):
    """
    Convertit du markdown simple en HTML sans dépendance externe.
    Gère les titres, paragraphes, listes, tableaux, séparateurs ---, images, liens, gras, italique et HTML brut.
    """
    lines = md_text.split('\n')
    output = []
    in_list = False

    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Lignes vides
        if not stripped:
            if in_list:
                output.append('</ul>')
                in_list = False
            i += 1
            continue

        # Si c'est du HTML brut (balise ouvrante ou fermante)
        if stripped.startswith('<') and not stripped.startswith('<http'):
            if in_list:
                output.append('</ul>')
                in_list = False
            output.append(line)
            i += 1
            continue

        # Séparateur horizontal Markdown (---)
        if re.match(r'^-{3,}$', stripped):
            if in_list:
                output.append('</ul>')
                in_list = False
            output.append('<hr>')
            i += 1
            continue

        # Tableaux Markdown (| col1 | col2 | suivi de |---|---|)
        if i + 1 < len(lines) and '|' in stripped and is_table_separator(lines[i + 1]):
            if in_list:
                output.append('</ul>')
                in_list = False

            headers = parse_table_row(stripped)
            output.append('<div class="table-wrapper">')
            output.append('  <table class="info-table">')
            output.append('    <thead>')
            output.append('      <tr>')
            for h in headers:
                output.append(f'        <th>{inline_format(h)}</th>')
            output.append('      </tr>')
            output.append('    </thead>')
            i += 2

            body_rows = []
            while i < len(lines):
                row_stripped = lines[i].strip()
                if (
                    not row_stripped
                    or '|' not in row_stripped
                    or row_stripped.startswith('<')
                    or re.match(r'^-{3,}$', row_stripped)
                ):
                    break
                body_rows.append(parse_table_row(row_stripped))
                i += 1

            if body_rows:
                output.append('    <tbody>')
                for row in body_rows:
                    output.append('      <tr>')
                    for cell in row:
                        output.append(f'        <td>{inline_format(cell)}</td>')
                    output.append('      </tr>')
                output.append('    </tbody>')

            output.append('  </table>')
            output.append('</div>')
            continue

        # Titres Markdown (#, ##, ###)
        if stripped.startswith('### '):
            if in_list:
                output.append('</ul>')
                in_list = False
            content = stripped[4:]
            output.append(f'<h3>{inline_format(content)}</h3>')
            i += 1
            continue
        elif stripped.startswith('## '):
            if in_list:
                output.append('</ul>')
                in_list = False
            content = stripped[3:]
            output.append(f'<h2>{inline_format(content)}</h2>')
            i += 1
            continue
        elif stripped.startswith('# '):
            if in_list:
                output.append('</ul>')
                in_list = False
            content = stripped[2:]
            output.append(f'<h1>{inline_format(content)}</h1>')
            i += 1
            continue

        # Éléments de liste (- ou *)
        if stripped.startswith('- ') or stripped.startswith('* '):
            if not in_list:
                output.append('<ul>')
                in_list = True
            item_text = stripped[2:]
            output.append(f'  <li>{inline_format(item_text)}</li>')
            i += 1
            continue
        else:
            if in_list:
                output.append('</ul>')
                in_list = False

        # Paragraphes normaux
        output.append(f'<p>{inline_format(stripped)}</p>')
        i += 1

    if in_list:
        output.append('</ul>')

    return '\n'.join(output)


def inline_format(text):
    """Formate les balises inline : gras, italique, images, liens."""
    # Gras : **texte**
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    # Italique : *texte*
    text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)

    # Images : ![alt](src) — évalué AVANT les liens [texte](url)
    def img_repl(match):
        alt = match.group(1).replace('"', '&quot;')
        src = match.group(2).strip()
        return f'<img src="{src}" alt="{alt}" loading="lazy">'

    text = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', img_repl, text)

    # Liens : [texte](url)
    def link_repl(match):
        label = match.group(1)
        url = match.group(2).strip()
        if url.startswith('http'):
            return f'<a href="{url}" target="_blank" rel="noopener">{label}</a>'
        return f'<a href="{url}">{label}</a>'

    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link_repl, text)
    return text


def render_template(template_str, context, config=None):
    """Rend un template HTML simple avec remplacement de variables, config et blocs if."""
    # Gestion des blocs {% if var %}...{% endif %}
    def if_repl(match):
        var_name = match.group(1).strip()
        inner_content = match.group(2)
        val = context.get(var_name)
        if val:
            return inner_content
        return ''

    pattern = re.compile(r'\{%\s*if\s+([a-zA-Z0-9_]+)\s*%\}(.*?)\{%\s*endif\s*%\}', re.DOTALL)
    rendered = pattern.sub(if_repl, template_str)

    # Remplacement des variables {{ var }}
    for k, v in context.items():
        rendered = rendered.replace(f'{{{{ {k} }}}}', str(v))
        rendered = rendered.replace(f'{{{{{k}}}}}', str(v))

    # Remplacement des variables {{ config.<clé> }}
    if config is not None:
        rendered = apply_config(rendered, config)

    # Nettoyage des variables non définies
    rendered = re.sub(r'\{\{\s*[a-zA-Z0-9_.]+\s*\}\}', '', rendered)
    return rendered


def build_redirect_html(target_url, canonical_url, title="Redirection - Les Caillasses"):
    """Génère une page HTML statique légère de redirection."""
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta http-equiv="refresh" content="0; url={target_url}">
  <link rel="canonical" href="{canonical_url}">
  <meta name="robots" content="noindex">
</head>
<body>
  <p>Cette page a été déplacée vers <a href="{target_url}">Le club ({target_url})</a>.</p>
</body>
</html>
"""


def build_sitemap_xml(canonical_urls):
    """Génère un fichier sitemap.xml minimal pour les pages principales."""
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for url in canonical_urls:
        lines.append('  <url>')
        lines.append(f'    <loc>{url}</loc>')
        lines.append('  </url>')
    lines.append('</urlset>')
    return '\n'.join(lines) + '\n'


def build_site():
    """Génère tout le site statique dans dist/ à partir de content/ et templates/."""
    base_dir = os.path.dirname(os.path.abspath(__file__))
    content_dir = os.path.join(base_dir, 'content')
    templates_dir = os.path.join(base_dir, 'templates')
    dist_dir = os.path.join(base_dir, 'dist')

    base_template_path = os.path.join(templates_dir, 'base.html')
    if not os.path.exists(base_template_path):
        print(f"Erreur : gabarit introuvable à {base_template_path}")
        sys.exit(1)

    with open(base_template_path, 'r', encoding='utf-8') as f:
        base_template = f.read()

    config = load_config(content_dir)
    site_url = str(config.get('site_url', 'https://lescaillasses.org')).strip().rstrip('/')
    announcement = apply_config(str(config.get('announcement', '')).strip(), config)

    # Recrée dist/ proprement
    if os.path.exists(dist_dir):
        shutil.rmtree(dist_dir)
    os.makedirs(dist_dir, exist_ok=True)

    # Copie assets/, .nojekyll et CNAME dans dist/
    assets_src = os.path.join(base_dir, 'assets')
    if os.path.exists(assets_src):
        shutil.copytree(assets_src, os.path.join(dist_dir, 'assets'))
        print("✓ Copié : assets/ -> dist/assets/")

    nojekyll_src = os.path.join(base_dir, '.nojekyll')
    if os.path.exists(nojekyll_src):
        shutil.copy2(nojekyll_src, os.path.join(dist_dir, '.nojekyll'))
        print("✓ Copié : .nojekyll -> dist/.nojekyll")

    cname_src = os.path.join(base_dir, 'CNAME')
    if os.path.exists(cname_src):
        shutil.copy2(cname_src, os.path.join(dist_dir, 'CNAME'))
        print("✓ Copié : CNAME -> dist/CNAME")

    # Association fichier source markdown -> fichier de sortie HTML
    pages_map = {
        'accueil.md': 'index.html',
        'les-cours.md': 'les-cours.html',
        'la-salle.md': 'la-salle.html',
        'info-falaises.md': 'info-falaises.html',
        'le-club.md': 'le-club.html',
    }

    # Pages de redirection statiques pour préserver les anciennes URLs
    redirects = {
        'autres-activites.html': ('le-club.html', 'Autres activités - Les Caillasses'),
        'historique.html': ('le-club.html', 'Historique - Les Caillasses'),
    }

    print("=== Construction du site 'Les Caillasses' dans dist/ ===")

    sitemap_urls = []

    for src_name, out_name in pages_map.items():
        src_path = os.path.join(content_dir, src_name)
        if not os.path.exists(src_path):
            print(f"Avertissement : fichier manquant {src_name}")
            continue

        with open(src_path, 'r', encoding='utf-8') as f:
            raw_text = apply_config(f.read(), config)

        meta, md_body = parse_frontmatter(raw_text)

        hero_image = meta.get('hero_image', 'assets/images/hero-diois.jpg').lstrip('/')
        if out_name == 'index.html':
            canonical_url = f"{site_url}/"
        else:
            canonical_url = f"{site_url}/{out_name.lstrip('/')}"
        og_image = f"{site_url}/{hero_image}"
        sitemap_urls.append(canonical_url)

        section_map = {
            'index.html': 'accueil',
            'les-cours.html': 'cours',
            'la-salle.html': 'salle',
            'info-falaises.html': 'falaises',
            'le-club.html': 'club',
        }

        # Contexte pour le gabarit
        context = {
            'section_id': section_map.get(out_name, 'accueil'),
            'title': meta.get('title', 'Les Caillasses'),
            'subtitle': meta.get('subtitle', ''),
            'meta_title': meta.get('meta_title', 'Les caillasses'),
            'meta_description': meta.get('meta_description', "Club d'escalade Les caillasses à Die"),
            'hero_image': hero_image,
            'og_image': og_image,
            'canonical_url': canonical_url,
            'announcement': announcement,
            'lead': meta.get('lead', ''),
            'content': markdown_to_html(md_body),
            'active_index': 'active' if out_name == 'index.html' else '',
            'active_cours': 'active' if out_name == 'les-cours.html' else '',
            'active_salle': 'active' if out_name == 'la-salle.html' else '',
            'active_falaises': 'active' if out_name == 'info-falaises.html' else '',
            'active_club': 'active' if out_name == 'le-club.html' else '',
            'aria_current_index': 'aria-current="page"' if out_name == 'index.html' else '',
            'aria_current_cours': 'aria-current="page"' if out_name == 'les-cours.html' else '',
            'aria_current_salle': 'aria-current="page"' if out_name == 'la-salle.html' else '',
            'aria_current_falaises': 'aria-current="page"' if out_name == 'info-falaises.html' else '',
            'aria_current_club': 'aria-current="page"' if out_name == 'le-club.html' else '',
        }

        html_out = render_template(base_template, context, config=config)
        out_path = os.path.join(dist_dir, out_name)
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(html_out)

        print(f"✓ Généré : dist/{out_name} depuis content/{src_name}")

    for old_name, (target_url, page_title) in redirects.items():
        redirect_canonical = f"{site_url}/{target_url.lstrip('/')}"
        redirect_html = build_redirect_html(target_url, redirect_canonical, page_title)
        out_path = os.path.join(dist_dir, old_name)
        with open(out_path, 'w', encoding='utf-8') as f:
            f.write(redirect_html)
        print(f"✓ Redirection générée : dist/{old_name} -> {target_url}")

    sitemap_path = os.path.join(dist_dir, 'sitemap.xml')
    with open(sitemap_path, 'w', encoding='utf-8') as f:
        f.write(build_sitemap_xml(sitemap_urls))
    print(f"✓ Généré : dist/sitemap.xml ({len(sitemap_urls)} URLs)")

    print("\n✓ Site généré avec succès dans dist/ !")


if __name__ == '__main__':
    build_site()
