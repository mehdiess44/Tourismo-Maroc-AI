// @vitest-environment jsdom
import React from 'react';
import {afterEach, beforeEach, describe, expect, it, vi} from 'vitest';
import {cleanup, fireEvent, render, screen, waitFor, within} from '@testing-library/react';
import userEvent from '@testing-library/user-event';

vi.mock('./TripPlanner', () => ({default: ({departureId}: {departureId:string}) => <p>Départ : {departureId}</p>}));
vi.mock('./api', () => ({api: vi.fn()}));

import {api} from './api';
import {App} from './main';

const call=vi.mocked(api);
const catalog=[
  {id:'bab-mansour',name:'Bab Mansour',kind:'monument',aliases:['Bab El Mansour'],related:[],facts:[]},
  {id:'dar-jamai',name:'Dar Jamaï',kind:'monument',aliases:[],related:[],facts:[]},
  {id:'zellige',name:'Zellige',kind:'artisanat',aliases:['Zellij'],related:['dar-jamai'],facts:[{text:'La Fondation nationale des musées indique que la restauration du palais Dar Jamaï à Meknès a conservé le zellige.',url:'https://fnm.ma/museums/37',passage:'À propos du musée, paragraphe de la restauration lancée en 2019'}]},
];
const places={'bab-mansour':{name:'Bab Mansour',position:[33.89,-5.56]},'dar-jamai':{name:'Dar Jamaï',position:[33.89,-5.57]}};

beforeEach(()=>{
  call.mockImplementation(async (path) => {
    if(path==='/catalog')return catalog as never;
    if(path==='/places')return places as never;
    if(path.startsWith('/entities/'))return catalog.find(item=>item.id===path.split('/').at(-1)) as never;
    throw new Error('Unexpected request');
  });
});
afterEach(()=>{cleanup();call.mockReset();});

async function photoForm(){
  render(<App/>);
  await screen.findByText('Zellige');
  fireEvent.click(screen.getByRole('button',{name:'Identifier une photo'}));
  return screen.getByRole('button',{name:'Analyser la photo'});
}
function submitPhoto(){
  fireEvent.submit(screen.getByLabelText(/Photo/,{selector:'input[type="file"]'}).closest('form')!);
}

describe('parcours photo et fiches de B',()=>{
  it('attend la réponse avant de signaler un catalogue vide et permet son rechargement',async()=>{
    let finish!: (items: typeof catalog)=>void;
    const pending = new Promise<typeof catalog>(resolve=>{finish=resolve;});
    call.mockImplementationOnce(()=>pending as never);
    render(<App/>);
    expect(screen.getByText('Chargement du catalogue…')).toBeTruthy();
    expect(screen.queryByText(/Aucune fiche trouvée/)).toBeNull();
    finish([]);
    fireEvent.click(await screen.findByRole('button',{name:'Recharger le catalogue'}));
    expect(await screen.findByRole('button',{name:/artisanat Zellige/i})).toBeTruthy();
  });
  it('retrouve un alias, charge la fiche exacte et ouvre le lieu associé',async()=>{
    render(<App/>);
    fireEvent.change(screen.getByRole('textbox',{name:'Rechercher dans le catalogue'}),{target:{value:'zellij'}});
    fireEvent.click(await screen.findByRole('button',{name:/Zellige/}));
    expect(await screen.findByText(/restauration du palais Dar Jamaï/)).toBeTruthy();
    expect(screen.getByRole('link',{name:/À propos du musée/}).getAttribute('href')).toBe('https://fnm.ma/museums/37');
    fireEvent.click(screen.getByRole('button',{name:'Dar Jamaï'}));
    await screen.findByRole('button',{name:'Partir de ce lieu'});
    fireEvent.click(screen.getByRole('button',{name:'Partir de ce lieu'}));
    expect(await screen.findByText('Départ : dar-jamai')).toBeTruthy();
    expect(call).toHaveBeenCalledWith('/entities/zellige');
  });

  it('réessaie après un fichier invalide et confirme le candidat',async()=>{
    let attempts=0;
    call.mockImplementation(async path=>{
      if(path==='/recognitions'){
        attempts++;
        if(attempts===1)throw new Error('Image illisible.');
        return {status:'candidate',candidates:[{id:'bab-mansour',score:.9}]} as never;
      }
      if(path==='/catalog')return catalog as never;
      if(path==='/places')return places as never;
      if(path==='/entities/bab-mansour')return catalog[0] as never;
      throw new Error('Unexpected request');
    });
    await photoForm();
    const input=screen.getByLabelText(/Photo/,{selector:'input[type="file"]'});
    fireEvent.change(input,{target:{files:[new File(['bad'],'bad.jpg',{type:'image/jpeg'})]}});
    submitPhoto();
    await screen.findByRole('alert');
    fireEvent.change(input,{target:{files:[new File(['good'],'good.jpg',{type:'image/jpeg'})]}});
    submitPhoto();
    const confirm=await screen.findByRole('button',{name:'Confirmer Bab Mansour'});
    fireEvent.click(confirm);
    expect(await screen.findByRole('heading',{name:'Bab Mansour'})).toBeTruthy();
    expect(attempts).toBe(2);
  });

  it('ignore une ancienne réponse après changement de type et permet une correction',async()=>{
    let resolveOld!: (value: unknown)=>void;
    let attempts=0;
    call.mockImplementation(async path=>{
      if(path==='/recognitions'){
        attempts++;
        return (attempts===1 ? new Promise(resolve=>{resolveOld=resolve;}) : Promise.resolve({status:'uncertain',candidates:[{id:'bab-mansour',score:.4}]})) as never;
      }
      if(path==='/catalog')return catalog as never;
      if(path==='/places')return places as never;
      if(path==='/entities/zellige')return catalog[2] as never;
      throw new Error('Unexpected request');
    });
    await photoForm();
    const input=screen.getByLabelText(/Photo/,{selector:'input[type="file"]'});
    fireEvent.change(input,{target:{files:[new File(['a'],'a.jpg',{type:'image/jpeg'})]}});
    submitPhoto();
    await screen.findByRole('status');
    fireEvent.change(screen.getByRole('combobox',{name:'Type de sujet'}),{target:{value:'artisanat'}});
    submitPhoto();
    await screen.findByText(/Identification incertaine/);
    resolveOld({status:'candidate',candidates:[{id:'dar-jamai',score:.99}]});
    await waitFor(()=>expect(screen.queryByRole('button',{name:'Confirmer Dar Jamaï'})).toBeNull());
    fireEvent.change(screen.getByRole('textbox',{name:'Corriger ou rechercher une fiche'}),{target:{value:'zellij'}});
    fireEvent.click(within(document.querySelector('.manual-results')!).getByRole('button',{name:'Zellige'}));
    expect(await screen.findByText(/restauration du palais Dar Jamaï/)).toBeTruthy();
  });

  it('garde la recherche manuelle si le modèle est indisponible ou la recherche est vide',async()=>{
    call.mockImplementation(async path=>{
      if(path==='/recognitions')return {status:'unavailable',candidates:[]} as never;
      if(path==='/catalog')return catalog as never;
      if(path==='/places')return places as never;
      throw new Error('Unexpected request');
    });
    await photoForm();
    const input=screen.getByLabelText(/Photo/,{selector:'input[type="file"]'});
    fireEvent.change(input,{target:{files:[new File(['a'],'a.jpg',{type:'image/jpeg'})]}});
    submitPhoto();
    await screen.findByText(/modèle visuel est indisponible/);
    fireEvent.change(screen.getByRole('textbox',{name:'Corriger ou rechercher une fiche'}),{target:{value:'inconnu'}});
    expect(screen.getByText('Aucune fiche trouvée.')).toBeTruthy();
    fireEvent.click(screen.getByRole('button',{name:'Parcourir les douze fiches'}));
    expect(await screen.findByRole('heading',{name:'Monuments et artisanat'})).toBeTruthy();
  });

  it('permet de rejoindre le parcours photo et la recherche au clavier',async()=>{
    const user=userEvent.setup();
    render(<App/>);
    await screen.findByText('Zellige');
    await user.tab();
    expect(document.activeElement).toBe(screen.getByRole('button',{name:'Catalogue'}));
    await user.tab();
    expect(document.activeElement).toBe(screen.getByRole('button',{name:'Identifier une photo'}));
    await user.keyboard('{Enter}');
    expect(await screen.findByRole('textbox',{name:'Corriger ou rechercher une fiche'})).toBeTruthy();
    await user.tab();
    expect(document.activeElement).toBe(screen.getByRole('button',{name:'Créer une promenade'}));
  });
});
