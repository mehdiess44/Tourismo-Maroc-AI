export async function api<T>(url:string, init?:RequestInit):Promise<T>{
  const response = await fetch(url, init);
  if (!response.ok) {
    const value = await response.json().catch(()=>({}));
    const message = response.status === 422
      ? 'Demande invalide. Vérifiez les champs saisis.'
      : response.status >= 500
        ? 'Erreur technique du service. Réessayez plus tard.'
        : 'La demande a échoué. Réessayez.';
    throw new Error(typeof value.detail==='string' ? value.detail : message);
  }
  return response.json();
}
