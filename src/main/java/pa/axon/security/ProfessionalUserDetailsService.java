package pa.axon.security;

import java.util.Locale;
import org.springframework.security.core.userdetails.UserDetails;
import org.springframework.security.core.userdetails.UserDetailsService;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import pa.axon.domain.IdoneidadRepository;
import pa.axon.domain.ProfessionalRepository;
import pa.axon.domain.RegistroIdoneidad;

/**
 * Busca profesionales por idoneidad, sin distinguir mayúsculas. Lo crea SecurityConfig. Tener cuenta no da
 * acceso a nada (RS-03). PB-29 (DEC-51): además, la idoneidad debe estar VIGENTE en el registro oficial; si
 * no está o está suspendida o vencida, la cuenta queda deshabilitada y el login falla con el aviso genérico.
 */
public class ProfessionalUserDetailsService implements UserDetailsService {

    private final ProfessionalRepository professionals;
    private final IdoneidadRepository registro;

    public ProfessionalUserDetailsService(ProfessionalRepository professionals, IdoneidadRepository registro) {
        this.professionals = professionals;
        this.registro = registro;
    }

    @Override
    public UserDetails loadUserByUsername(String idoneidad) throws UsernameNotFoundException {
        String numero = idoneidad.trim().toUpperCase(Locale.ROOT);
        return professionals.findByIdoneidad(numero)
                .map(p -> AxonUser.professional(p.getId(), p.getIdoneidad(), p.getNombre(), p.getInstitucion(),
                        p.getHashClave(), vigente(p.getIdoneidad())))
                .orElseThrow(() -> new UsernameNotFoundException("profesional"));
    }

    boolean vigente(String numero) {
        return registro.findById(numero).map(RegistroIdoneidad::isVigente).orElse(false);
    }
}
