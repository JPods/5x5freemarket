#!/usr/bin/env python3
"""Make the city's workbooks from projects/city-package.json: python make_workbooks.py   (needs openpyxl)

Writes, in projects/: city-package.xlsx (everything), 0_city_package.xlsx (the package and its four
groups) and one workbook for each project, in the layout the country workbooks use. The city's
workbooks are made from the package, not the other way round: change ../country or city.json,
run build_site.py, then this.
"""
import glob, json, os, re
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.worksheet.datavalidation import DataValidation

HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'projects')
LISTS = {
    'project.status': ['open', 'active', 'on_hold', 'review', 'complete', 'canceled'],
    'project.category': ['sprint', 'maintenance', 'implementation', 'support', 'internal'],
    'priority': [1, 2, 3, 4, 5, 6],
    'action.status': ['open', 'active', 'on_hold', 'review', 'complete', 'canceled'],
    'action.action_type': ['call', 'email', 'visit', 'meeting', 'demo', 'follow_up', 'task', 'other'],
    'action.kanban_column': ['Backlog', 'Planning', 'InProcess', 'Review', 'Complete'],
    'action.difficulty': [1, 2, 3, 5, 8, 13, 21],
}
PROJECT = ['key', 'name', 'category', 'status', 'priority', 'intent', 'situation', 'objective.summary', 'logistics.budget', 'dt_start', 'dt_end', 'parent', 'group']
ACTION = ['key', 'action', 'description', 'assigned_to', 'status', 'priority', 'action_type', 'kanban_column', 'difficulty', 'dt_start', 'dt_deadline', 'duration', 'sequence', 'parent', 'project']
README = [
    'Stage a project for WebClerk',
    '',
    '1. Sheet "project": one row for each project. "key" is your own short name for it. It is kept',
    '   on the record as a tag (key:CY-2.1), and a second load of the same key changes that record.',
    '   "parent" is the key of the project this one sits under; leave it blank for a top project.',
    '   "group" on a project is a label for the pictures (Energy, Mobility, Water). It is not loaded.',
    '2. Sheet "action": one row for each action. "key" is your own short name, kept the same way.',
    '   "parent" is the key of the action this one sits under; leave it blank for a top action.',
    '   "project" is the key of its project; it may be blank when the workbook holds one project.',
    '3. Column headings are the WebClerk field names. Do not rename them. You may delete a column you do not use.',
    '4. Dates are typed as dates (2026-12-01). A date means the end of that day, your local time.',
    '5. "assigned_to" is the email of a staff contact. Separate several with a semicolon; the first is responsible.',
    '6. "duration" is in days. "sequence" orders actions within the project.',
    '7. Allowed values are on the "lists" sheet; cells with a list offer them as a dropdown.',
]
HEAD, FILL = Font(bold=True, color='FFFFFF'), PatternFill('solid', fgColor='1F4E78')


def value(record, column):
    for part in column.split('.'):
        record = record.get(part, '') if isinstance(record, dict) else ''
    return record


def sheet(ws, columns, records, widths):
    ws.append(columns)
    for c in ws[1]:
        c.font, c.fill = HEAD, FILL
    for r in records:
        ws.append([value(r, c) for c in columns])
    for i, w in enumerate(widths):
        ws.column_dimensions[ws.cell(1, i + 1).column_letter].width = w
    ws.freeze_panes = 'B2'
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(vertical='top', wrap_text=True)


def workbook(name, projects, actions):
    wb = Workbook()
    readme = wb.active; readme.title = 'readme'
    for line in README:
        readme.append([line])
    readme['A1'].font = Font(bold=True, size=14); readme.column_dimensions['A'].width = 110
    p, a = wb.create_sheet('project'), wb.create_sheet('action')
    sheet(p, PROJECT, projects, [9, 34, 16, 10, 9, 44, 50, 50, 16, 12, 12, 9, 12])
    sheet(a, ACTION, actions, [10, 40, 60, 30, 10, 9, 13, 15, 10, 12, 12, 10, 10, 8, 9])
    lists = wb.create_sheet('lists')
    lists.append(list(LISTS))
    for c in lists[1]:
        c.font, c.fill = HEAD, FILL
    for i, values in enumerate(LISTS.values()):
        for j, v in enumerate(values):
            lists.cell(j + 2, i + 1, v)
        lists.column_dimensions[lists.cell(1, i + 1).column_letter].width = 22
    for ws, columns, drops in ((p, PROJECT, [('status', 'project.status'), ('category', 'project.category'), ('priority', 'priority')]),
                               (a, ACTION, [('status', 'action.status'), ('priority', 'priority'), ('action_type', 'action.action_type'),
                                            ('kanban_column', 'action.kanban_column'), ('difficulty', 'action.difficulty')])):
        for col, name_ in drops:
            letter = lists.cell(1, list(LISTS).index(name_) + 1).column_letter
            dv = DataValidation(type='list', formula1=f"=lists!${letter}$2:${letter}${len(LISTS[name_]) + 1}", allow_blank=True)
            target = ws.cell(1, columns.index(col) + 1).column_letter
            dv.add(f'{target}2:{target}500'); ws.add_data_validation(dv)
    wb.save(os.path.join(HERE, name)); print('wrote', name)


def main():
    data = json.load(open(os.path.join(HERE, 'city-package.json'), encoding='utf-8'))['data']
    projects, actions = data['project'], data['action']
    for old in glob.glob(os.path.join(HERE, '*.xlsx')):
        os.remove(old)
    parents = {p.get('parent') for p in projects}
    workbook('city-package.xlsx', projects, actions)
    workbook('0_city_package.xlsx', [p for p in projects if p['key'] in parents], [])
    for p in projects:
        if p['key'] in parents:
            continue
        number = p['key'].split('-', 1)[1]
        words = re.sub(r'[^a-z0-9]+', '_', p['name'][p['name'].index(number) + len(number):].lower()).strip('_')
        workbook(f'{number}_{words}.xlsx', [p], [a for a in actions if a['project'] == p['key']])


if __name__ == '__main__':
    main()
