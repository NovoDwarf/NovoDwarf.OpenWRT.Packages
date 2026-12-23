"""Validate all package inputs before the signing container is started."""
import json
from zipfile import ZipFile


def validate_inputs(inputs, packages, required):
    manifests = {}
    versions = {}
    
    for name, (project, _) in packages.items():
        with ZipFile(inputs / (name + '.zip')) as archive:
            entries = archive.namelist()
            if len(entries) != len(set(entries)):
                raise ValueError(f'{name}: duplicate archive entries')
            manifest = json.loads(archive.read('package.json'))
           
            if manifest['name'] != name or not manifest['targets'] or not manifest['files']:
                raise ValueError(f'{name}: invalid package manifest')
          
            if versions.setdefault(project, manifest['version']) != manifest['version']:
                raise ValueError(f'{project}: inconsistent package versions')
           
            files = set(manifest.get('scripts', {}).values())
            
            for cpu in set(manifest['targets'].values()):
                files.update(src.replace('{cpu}', cpu) for src in manifest['files'].values())
           
            for path in files:
                if path not in entries or archive.getinfo(path).is_dir():
                    raise ValueError(f'{name}: missing file {path}')
           
            manifests[name] = manifest

    for name, manifest in manifests.items():
        linked = set(manifest.get('sameRelease', []))
       
        if not set(required.get(name, [])) <= linked:
            raise ValueError(f'{name}: missing required release link')
       
        deps = set(manifest.get('depends', []))
       
        if not linked <= deps or not linked <= manifests.keys():
            raise ValueError(f'{name}: missing same-release dependency')
      
        for dep in deps & manifests.keys():
            other = manifests[dep]
           
            if not manifest['targets'].keys() <= other['targets'].keys():
                raise ValueError(f'{name}: missing architecture for {dep}')
            
            if dep in linked and (packages[name][0] != packages[dep][0] or any(manifest[k] != other[k] for k in ('version', 'revision', 'targets'))):
                raise ValueError(f'{name}: incompatible release of {dep}')

