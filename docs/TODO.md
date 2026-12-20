# Note tecniche

## Gestione della cache dei JSON

Durante lo sviluppo, se il browser continua a caricare versioni obsolete dei JSON, si può utilizzare temporaneamente `cache: "no-store"` nella funzione `fetchJSON()`.

Questa impostazione non dovrà essere mantenuta nella versione definitiva del sito.

Quando si presenterà concretamente la necessità, verrà valutata una strategia di gestione degli aggiornamenti della cache, ad esempio attraverso il versionamento degli URL o dei file.
