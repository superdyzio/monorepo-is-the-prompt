#!/usr/bin/env python3
"""make_xl.py <template_dir>: grow the 12-project shop workspace to 52 projects for the scale experiment (exp8).

Adds 10 business domains x 4 libraries (feature, ui, data-access, util) under libs/<domain>/, each a copy of an
existing library's config (same Nx inference, same eslint/vitest setup), with tags scope:<domain> / type:<type>,
a depConstraint per domain (own scope + shared), path aliases, a little real code and specs.
Every feature and ui library renders prices through shared formatPrice, so the blast radius of shared-util-format
grows from 6 to 26 consumers. Nothing is wired into the apps (domains are back-office modules).
"""
import json, os, re, shutil, sys

ROOT = sys.argv[1]
DOMAINS = ['loyalty', 'shipping', 'payments', 'inventory', 'marketing', 'support', 'reporting', 'invoicing', 'returns', 'suppliers']
LABEL = {'loyalty': 'Loyalty points', 'shipping': 'Shipments', 'payments': 'Payments', 'inventory': 'Stock movements',
         'marketing': 'Campaigns', 'support': 'Support tickets', 'reporting': 'Daily revenue', 'invoicing': 'Invoices',
         'returns': 'Returns', 'suppliers': 'Supplier orders'}
ITEMS = [(1, 'Kowalska', 249.0, '2026-03-14T10:12:00'), (2, 'Nowak', 1299.5, '2026-03-15T09:00:00'),
         (3, 'Wiśniewski', 89.99, '2026-03-16T16:45:00')]


def cls(d):
    return d[0].upper() + d[1:]


def copy_skeleton(src_rel, dst_rel, old_name, new_name, old_prefix=None, new_prefix=None):
    src, dst = os.path.join(ROOT, src_rel), os.path.join(ROOT, dst_rel)
    os.makedirs(os.path.join(dst, 'src', 'lib'), exist_ok=True)
    for f in ['project.json', 'README.md', 'vite.config.mts', 'tsconfig.json', 'tsconfig.lib.json', 'eslint.config.mjs',
              'tsconfig.spec.json', 'src/test-setup.ts']:
        s = open(os.path.join(src, f)).read()
        s = s.replace(src_rel, dst_rel).replace(old_name, new_name)
        if old_prefix and f in ('eslint.config.mjs', 'project.json'):
            s = s.replace(f"prefix: '{old_prefix}'", f"prefix: '{new_prefix}'").replace(f'"prefix": "{old_prefix}"', f'"prefix": "{new_prefix}"')
        open(os.path.join(dst, f), 'w').write(s)


def write(rel, s):
    p = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w').write(s)


def fmt_pln(x):
    i, f = f'{abs(x):.2f}'.split('.')
    i = re.sub(r'\B(?=(\d{3})+(?!\d))', ' ', i)
    return f'{i},{f} zł'


paths, constraints = {}, []
for d in DOMAINS:
    C = cls(d)
    names = {t: f'{d}-{t}' for t in ('feature', 'ui', 'data-access', 'util')}
    # util + data-access: plain TS (skeleton = shared/util-format); feature + ui: Angular (skeleton = admin/feature-products)
    for t in ('util', 'data-access'):
        copy_skeleton('libs/shared/util-format', f'libs/{d}/{t}', 'shared-util-format', names[t], 'fmt', d)
    for t in ('feature', 'ui'):
        copy_skeleton('libs/admin/feature-products', f'libs/{d}/{t}', 'admin-feature-products', names[t], 'admin', d)
    for t in names:
        pj = os.path.join(ROOT, f'libs/{d}/{t}/project.json')
        j = json.load(open(pj))
        j['tags'] = [f'scope:{d}', f'type:{t}']
        json.dump(j, open(pj, 'w'), indent=2)
        open(pj, 'a').write('\n')
        paths[f'@shop-ws/{names[t]}'] = [f'./libs/{d}/{t}/src/index.ts']
    constraints.append({'sourceTag': f'scope:{d}', 'onlyDependOnLibsWithTags': [f'scope:{d}', 'scope:shared']})
    # util
    write(f'libs/{d}/util/src/lib/{d}-util.ts', f"""/** Sum of {LABEL[d].lower()} amounts, rounded to grosze. */
export function sum{C}(amounts: number[]): number {{
  return Math.round(amounts.reduce((a, b) => a + b, 0) * 100) / 100;
}}
""")
    write(f'libs/{d}/util/src/lib/{d}-util.spec.ts', f"""import {{ sum{C} }} from './{d}-util';

describe('sum{C}', () => {{
  it('adds amounts and rounds to grosze', () => {{
    expect(sum{C}([0.1, 0.2])).toBe(0.3);
  }});
}});
""")
    write(f'libs/{d}/util/src/index.ts', f"export * from './lib/{d}-util';\n")
    # data-access
    rows = ',\n'.join(f"  {{ id: {i}, customer: '{c}', amount: {a}, createdAt: '{dt}' }}" for i, c, a, dt in ITEMS)
    write(f'libs/{d}/data-access/src/lib/{d}-data.ts', f"""export interface {C}Entry {{
  id: number;
  customer: string;
  /** Amount in PLN, gross. */
  amount: number;
  createdAt: string;
}}

export const {d.upper()}_ENTRIES: {C}Entry[] = [
{rows},
];

export function get{C}Entries(): {C}Entry[] {{
  return {d.upper()}_ENTRIES;
}}
""")
    write(f'libs/{d}/data-access/src/lib/{d}-data.spec.ts', f"""import {{ get{C}Entries }} from './{d}-data';

describe('get{C}Entries', () => {{
  it('returns the fixture entries', () => {{
    expect(get{C}Entries().length).toBe(3);
  }});
}});
""")
    write(f'libs/{d}/data-access/src/index.ts', f"export * from './lib/{d}-data';\n")
    # ui
    write(f'libs/{d}/ui/src/lib/{d}-amount.ts', f"""import {{ Component, input }} from '@angular/core';
import {{ formatPrice }} from '@shop-ws/shared-util-format';

/** Amount cell used across {LABEL[d].lower()} screens. */
@Component({{
  selector: '{d}-amount',
  template: `<span class="amount">{{{{ text() }}}}</span>`,
}})
export class {C}Amount {{
  readonly value = input.required<number>();

  protected text(): string {{
    return formatPrice(this.value());
  }}
}}
""")
    write(f'libs/{d}/ui/src/lib/{d}-amount.spec.ts', f"""import {{ TestBed }} from '@angular/core/testing';
import {{ {C}Amount }} from './{d}-amount';

describe('{C}Amount', () => {{
  it('renders the amount in złoty', async () => {{
    const fixture = TestBed.createComponent({C}Amount);
    fixture.componentRef.setInput('value', 1299.5);
    await fixture.whenStable();
    expect((fixture.nativeElement as HTMLElement).textContent).toBe('1 299,50 zł');
  }});
}});
""")
    write(f'libs/{d}/ui/src/index.ts', f"export * from './lib/{d}-amount';\n")
    # feature
    total = round(sum(a for _, _, a, _ in ITEMS), 2)
    write(f'libs/{d}/feature/src/lib/{d}-page.ts', f"""import {{ Component }} from '@angular/core';
import {{ get{C}Entries }} from '@shop-ws/{d}-data-access';
import {{ {C}Amount }} from '@shop-ws/{d}-ui';
import {{ sum{C} }} from '@shop-ws/{d}-util';
import {{ formatDate, formatPrice }} from '@shop-ws/shared-util-format';

/** Back office: {LABEL[d].lower()}. */
@Component({{
  selector: '{d}-page',
  imports: [{C}Amount],
  template: `
    <h1>{LABEL[d]}</h1>
    <table>
      @for (entry of entries; track entry.id) {{
        <tr class="entry-row">
          <td class="customer">{{{{ entry.customer }}}}</td>
          <td class="date">{{{{ date(entry.createdAt) }}}}</td>
          <td><{d}-amount [value]="entry.amount" /></td>
        </tr>
      }}
    </table>
    <p class="total">{{{{ total() }}}}</p>
  `,
}})
export class {C}Page {{
  protected readonly entries = get{C}Entries();

  protected total(): string {{
    return formatPrice(sum{C}(this.entries.map((e) => e.amount)));
  }}

  protected date(iso: string): string {{
    return formatDate(iso);
  }}
}}
""")
    write(f'libs/{d}/feature/src/lib/{d}-page.spec.ts', f"""import {{ TestBed }} from '@angular/core/testing';
import {{ {C}Page }} from './{d}-page';

describe('{C}Page', () => {{
  it('lists entries and the total in złoty', async () => {{
    const fixture = TestBed.createComponent({C}Page);
    await fixture.whenStable();
    const el = fixture.nativeElement as HTMLElement;
    expect(el.querySelectorAll('.entry-row').length).toBe(3);
    expect(el.querySelector('.amount')?.textContent).toBe('{fmt_pln(ITEMS[0][2])}');
    expect(el.querySelector('.total')?.textContent).toBe('{fmt_pln(total)}');
  }});
}});
""")
    write(f'libs/{d}/feature/src/index.ts', f"export * from './lib/{d}-page';\n")

# tsconfig paths
tb = os.path.join(ROOT, 'tsconfig.base.json')
j = json.load(open(tb))
j['compilerOptions']['paths'].update(paths)
json.dump(j, open(tb, 'w'), indent=2)
open(tb, 'a').write('\n')
# depConstraints: insert the domain constraints after the scope:catalog block
ec = os.path.join(ROOT, 'eslint.config.mjs')
s = open(ec).read()
anchor = "            {\n              sourceTag: 'scope:shared',"
assert anchor in s
block = ''.join(f"            {{\n              sourceTag: 'scope:{d}',\n              onlyDependOnLibsWithTags: ['scope:{d}', 'scope:shared'],\n            }},\n" for d in DOMAINS)
s = s.replace(anchor, block + anchor, 1)
open(ec, 'w').write(s)
print(f'added {len(DOMAINS) * 4} libraries')
