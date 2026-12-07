# Directorio centralizado de Aralí Logística

Ruta A, OpenLDAP. Base inicial del repositorio del Trabajo 3 de ISW-612.

| Equipo | Sistema | IP interna | Adaptadores | Función |
| --- | --- | --- | --- | --- |
| dir01 | Ubuntu Server 24.04 | 10.10.10.10/24 | Interna y NAT | Directorio |
| app01 | Ubuntu Server 24.04 | 10.10.10.20/24 | Interna y NAT | Cliente, proxy, SFTP y panel |
| pc01 | Debian 13 Cinnamon | 10.10.10.30/24 | Interna | Estación cliente |

## Primera etapa

1. Poner a las tres VM en la misma red interna de VirtualBox, por ejemplo arali-interna. Dejar pc01 sin NAT ni puerta de enlace predeterminada.
2. Sustituir APELLIDO por el apellido elegido en los FQDN dir01.APELLIDO.arali.test, app01.APELLIDO.arali.test y pc01.APELLIDO.arali.test. Configurar las IP internas en las interfaces correspondientes. Mantener NAT por DHCP en dir01 y app01.
3. Registrar las tres IP y sus FQDN en el DNS interno o en /etc/hosts de cada VM. Revisar con getent hosts que dir01 resuelva a 10.10.10.10. Sincronizar la hora y tomar las instantáneas antes de instalar el directorio y antes de unir los clientes.
4. Revisar directorio/usuarios.csv. Incluye las ocho cuentas del Taller 8, la cuenta de soporte derri.fernandez y once cuentas de demo. Si hay otro integrante, sustituir una cuenta de demo por su cuenta en TI. Verificar que los UID y GID no colisionen con cuentas locales.
5. Generar el LDIF base con Python 3. El script genera la base del dominio, las unidades, los grupos POSIX y las cuentas. Ejecutar su importación cuando exista el backend OpenLDAP para el sufijo indicado y se haya configurado el acceso administrativo cifrado. La generación no establece contraseñas. Consultar el documento del Taller 8 antes de habilitar cuentas o configurar políticas.

~~~sh
python3 directorio/generar_ldif.py directorio/usuarios.csv APELLIDO > carga.ldif
~~~

La carga inicial usa como DN base dc=APELLIDO,dc=arali,dc=test. Si el directorio ya contiene esa entrada base, conservarla y omitir el primer registro generado en la carga inicial. Los grupos y usuarios se deben crear una sola vez. Revisar la configuración de cn=config antes de cargar.

## Siguientes etapas

- Guardar los LDIF de cn=config, CA pública y configuración reproducible de las tres VM cuando se apliquen y verifiquen.
- Implementar TLS, ACL, políticas P-02/P-03, autenticación de clientes, matriz de acceso, sudo y permisos del Taller 8.
- Configurar el proxy y usar el script de reporte con su registro en formato nativo de Squid.
- Implementar el panel HTTPS y documentar sus permisos de servicio.

Mantener las credenciales y claves fuera del repositorio y del informe. Ejecutar las pruebas únicamente en las VM propias.

## Informe y evidencias

- `Trabajo 3 - Documento escrito.docx` contiene la instalación, el escaneo, la matriz de acceso, las pruebas, la investigación y la bitácora.
- `capturas/evidencias/` contiene imágenes de instalación y configuración. `capturas/pruebas/` reúne capturas del proceso de pruebas. Consultar el informe para identificar cuáles respaldan cada resultado.
- Los PCAP actuales se conservan fuera de Git. Wireshark detectó truncamiento en ambas trazas. Antes de entregar la carpeta de capturas, repetir las trazas y verificar que su lectura termine sin errores. Para el intento rechazado sin TLS, usar un valor ficticio y entregar las trazas revisadas por separado.
- La última evidencia revisada de la prueba 6 mantiene una regla local de sudo pendiente de verificar en dir01.
