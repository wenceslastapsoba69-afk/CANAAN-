package bf.canaan.app;

import com.google.androidbrowserhelper.locationdelegation.LocationDelegationExtraCommandHandler;

/**
 * Répond à Chrome pour le site ouvert dans l'application : la position (« Ajouter ma position », pour le livreur) et les
 * alertes sont demandées par Android au nom de CANAAN, et les alertes portent son nom et son logo. Sans ce service, Chrome
 * peut refuser la position au site une fois l'application reconnue (assetlinks.json).
 *
 * L'application ne lit jamais la position d'elle-même : seulement quand la page la demande, après un appui de la personne.
 */
public class DelegationService extends com.google.androidbrowserhelper.trusted.DelegationService {
    @Override
    public void onCreate() {
        super.onCreate();
        registerExtraCommandHandler(new LocationDelegationExtraCommandHandler());
    }
}
