"""Operaciones crear / actualizar (sin interfaz). Cada programa es independiente: si uno falla, los demas siguen."""
import os
from . import backup, scanner, settings, state
from .adapters import ADAPTERS
from .i18n import T

def context(prog, path):
    """(biblioteca, prefijo) si 'path' pertenece a un backup ya creado para ese programa."""
    path = os.path.abspath(path); root = state.find_root(path, prog)
    if not root: return None
    rel = os.path.relpath(path, root); name = state.lib_name(root)
    return root, (name if rel == "." else name + "/" + rel.replace(os.sep, "/"))

def is_missing(k, path):
    """True si este backup esta registrado para el programa 'k' pero ya no esta en el (p. ej. lo borraste en Serato)."""
    path = os.path.abspath(path); root = state.find_root(path, k)
    if not root or os.path.abspath(root) != path: return False
    ln = state.lib_name(root)
    scoped = {a: b for a, b in state.load(root, k).items() if a.split("/")[0] == ln}
    try: return bool(scoped) and not ADAPTERS[k]().is_present(scoped, ln)
    except Exception: return False

def _scan(path, prog):
    return scanner.scan(path, lambda n: prog(0, 0, T("Escaneando… {n} canciones", n=n)))

def create(path, progs, log, prog):
    path = os.path.abspath(path); name = state.lib_name(path)
    snap = scanner.flatten(_scan(path, prog), name); out, errs, n = [], [], len(progs)
    for i, k in enumerate(progs):
        label = ADAPTERS[k].label
        prog(i, n, T("Procesando {label}...", label=label))
        log(T("Agregando «{n}» a {label}...", n=name, label=label))
        run = f"{k}_{state.stamp()}"; backup.save_state(k, run)
        state.save(path, k, snap); state.register(path, k)
        try:
            msg = ADAPTERS[k]().sync(snap, log, run=run, scope=[name])
        except Exception as e:
            backup.restore_state(k, run); errs.append(f"{label}: {e}"); continue
        out.append({"k": k, "label": label, "lists": len(snap), "songs": sum(len(v) for v in snap.values()), "msg": msg})
    backup.prune(settings.get("keep"))
    return out, errs

def update(path, progs, log, prog):
    path = os.path.abspath(path); res, errs, node, n = [], [], None, len(progs)
    for i, k in enumerate(progs):
        label = ADAPTERS[k].label; ctx = context(k, path)
        if not ctx:
            errs.append(T("{label}: esta carpeta no está creada. Usa «Crear playlist».", label=label)); continue
        root, prefix = ctx
        if node is None:
            log(T("Releyendo carpeta y comparando con la última sincronización...")); node = _scan(path, prog)
        new = scanner.flatten(node, prefix); old = state.load(root, k); d = state.diff(old, new, prefix)
        mig = state.needs_migration(root, k); d["migrated"] = mig
        libname = state.lib_name(root); scoped = {kk: vv for kk, vv in old.items() if kk.split("/")[0] == libname}
        try: present = (not scoped) or ADAPTERS[k]().is_present(scoped, libname)
        except Exception: present = True
        d["repaired"] = (not present) and not mig                  # alguien borro el backup en el programa: se vuelve a crear
        if not state.changed(d):
            res.append((k, d, new, T("{label}: sin cambios, ya está al día.", label=label))); continue
        prog(i, n, T("Actualizando {label}...", label=label))
        run = f"{k}_{state.stamp()}"; backup.save_state(k, run)
        merged = state.merge(old, new, prefix); state.save(root, k, merged)
        try:
            msg = ADAPTERS[k]().sync(merged, log, run=run, scope=[state.lib_name(root)])
        except Exception as e:
            backup.restore_state(k, run); errs.append(f"{label}: {e}"); continue
        res.append((k, d, new, msg))
    backup.prune(settings.get("keep"))
    return res, errs
