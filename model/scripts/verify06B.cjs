const path=require('node:path'),fs=require('node:fs')
const root=path.resolve(__dirname,'..'),tmp=path.join(root,'tmp'),base=path.join(tmp,'ref')
const esbuild=require(path.join(base,'node_modules/esbuild'))
const read=f=>fs.readFileSync(path.join(root,f),'utf8')
const src=read('output/三园分景增修/分景清单.js')+'\n'+read('output/三园分景增修/装入副本.html').split('<script>')[1].split('function bindInstaller')[0]+'\nreturn {jobs:YMY_DATA.jobs,state:blockCodec({})}'
const {jobs,state}=new Function(src)()
let targets={}
for(const [ns,p,c] of jobs){
  let row=targets[p.unit]??=[]
  for(let [x,y,z,X,Y,Z,t] of p.boxes){
    let want=state.text(p.palette[t]),s=want.air?null:'minecraft:'+want.full
    for(let i=x;i<=X;i++)for(let j=y;j<=Y;j++)for(let k=z;k<=Z;k++)row.push([i,j,k,s])
  }
}
fs.writeFileSync(path.join(tmp,'targets06B.json'),JSON.stringify(targets))
const source=read('archivox.ts').split('async function verify(file)')[0]+'\n'+read('scripts/check06B.inc.ts')
esbuild.buildSync({stdin:{contents:source,resolveDir:root,loader:'ts'},bundle:true,target:'node20',format:'cjs',platform:'node',outfile:path.join(tmp,'verify06B.cjs'),nodePaths:[path.join(base,'node_modules')],alias:Object.fromEntries(Object.entries({'@voxel/project-file/v6Records':'project-file/src/v6Records.ts','@voxel/core/renderProtocol':'core/src/renderProtocol.ts','@voxel-studio/schematic/nbt-limits':'schematic/src/nbt-limits.ts','@voxel-studio/schematic/nbt':'schematic/src/exchange-common.ts'}).map(([a,b])=>[a,path.join(base,'packages',b)]))})
