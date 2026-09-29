package pa.axon.security;

import org.springframework.data.repository.Repository;

/** Solo se inserta: ni lectura masiva ni borrado (RS-07). */
public interface LoginAttemptRepository extends Repository<LoginAttempt, Long> {

    LoginAttempt save(LoginAttempt attempt);
}
