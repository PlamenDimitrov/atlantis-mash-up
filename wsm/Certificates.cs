using System.Net;
using System.Security.Cryptography;
using System.Security.Cryptography.X509Certificates;
using System.Text.RegularExpressions;

namespace Wsm;

/// This PC's own certificate authority. The game trusts it; the gateway's certificate is signed by it.
sealed class Certificates
{
    readonly X509Certificate2 authority;
    public string Note { get; private set; } = "";

    public Certificates(string root)
    {
        var folder = root == "" ? Path.Combine(AppContext.BaseDirectory, "certs") : Path.Combine(root, "wsm", "certs");
        authority = LoadOrCreate(folder);
        if (root != "") Trust(root, Path.Combine(root, "unreal", "AtlantisMashUp", "Content", "Certificates", "cacert.pem"));
    }

    /// The private key never leaves this PC: it is saved encrypted for this Windows user.
    static X509Certificate2 LoadOrCreate(string folder)
    {
        var file = Path.Combine(folder, "ca.key");
        if (File.Exists(file))
        {
            var saved = ProtectedData.Unprotect(File.ReadAllBytes(file), null, DataProtectionScope.CurrentUser);
            return new X509Certificate2(saved, (string?)null, X509KeyStorageFlags.Exportable);
        }
        using var key = ECDsa.Create(ECCurve.NamedCurves.nistP256);
        var request = new CertificateRequest($"CN=Atlantis MashUp CA ({Environment.MachineName})", key, HashAlgorithmName.SHA256);
        request.CertificateExtensions.Add(new X509BasicConstraintsExtension(true, true, 0, true));
        request.CertificateExtensions.Add(new X509KeyUsageExtension(X509KeyUsageFlags.KeyCertSign | X509KeyUsageFlags.CrlSign, true));
        request.CertificateExtensions.Add(new X509SubjectKeyIdentifierExtension(request.PublicKey, false));
        using var made = request.CreateSelfSigned(DateTimeOffset.UtcNow.AddDays(-1), DateTimeOffset.UtcNow.AddYears(10));
        var bytes = made.Export(X509ContentType.Pfx);
        Directory.CreateDirectory(folder);
        File.WriteAllBytes(file, ProtectedData.Protect(bytes, null, DataProtectionScope.CurrentUser));
        return new X509Certificate2(bytes, (string?)null, X509KeyStorageFlags.Exportable);
    }

    /// Made fresh each time the gateway opens, so a changed address needs nothing from anyone.
    public X509Certificate2 For(IPAddress address)
    {
        using var key = ECDsa.Create(ECCurve.NamedCurves.nistP256);
        var request = new CertificateRequest($"CN={address}", key, HashAlgorithmName.SHA256);
        var names = new SubjectAlternativeNameBuilder();
        names.AddIpAddress(address);
        names.AddDnsName(address.ToString()); // some TLS clients compare the address as a name
        request.CertificateExtensions.Add(names.Build());
        request.CertificateExtensions.Add(new X509BasicConstraintsExtension(false, false, 0, true));
        request.CertificateExtensions.Add(new X509KeyUsageExtension(X509KeyUsageFlags.DigitalSignature, true));
        request.CertificateExtensions.Add(new X509EnhancedKeyUsageExtension(new OidCollection { new("1.3.6.1.5.5.7.3.1") }, false));
        request.CertificateExtensions.Add(X509AuthorityKeyIdentifierExtension.CreateFromCertificate(authority, true, false));
        var serial = RandomNumberGenerator.GetBytes(16);
        serial[0] &= 0x7F;
        using var signed = request.Create(authority, DateTimeOffset.UtcNow.AddDays(-1), DateTimeOffset.UtcNow.AddDays(30), serial);
        using var whole = signed.CopyWithPrivateKey(key);
        // Windows cannot serve TLS with a key that only lives in memory, hence the round trip.
        return new X509Certificate2(whole.Export(X509ContentType.Pfx));
    }

    /// Writes the game's trust list: the engine's public authorities plus ours. Only the public
    /// certificate goes in. Unreal ships this file in the package.
    void Trust(string root, string bundle)
    {
        // package/build.ps1 names the engine this project is built with.
        var script = Path.Combine(root, "package", "build.ps1");
        var engine = File.Exists(script) ? Regex.Match(File.ReadAllText(script), @"\$Engine\s*=\s*'([^']+)'").Groups[1].Value : "";
        var common = Path.Combine(engine, "Engine", "Content", "Certificates", "ThirdParty", "cacert.pem");
        var publicOnes = engine != "" && File.Exists(common) ? File.ReadAllText(common) : "";
        var text = publicOnes + "\n# This PC's authority, written by WSM\n" + authority.ExportCertificatePem() + "\n";
        if (File.Exists(bundle) && File.ReadAllText(bundle) == text) return;
        Directory.CreateDirectory(Path.GetDirectoryName(bundle)!);
        File.WriteAllText(bundle, text);
        Note = "Trust list written for the game. Restart the Unreal editor, and rebuild packaged games.";
    }
}
