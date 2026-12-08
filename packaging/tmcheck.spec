Name:           tmcheck
Version:        1.1.0
Release:        1%{?dist}
Summary:        Telemetry limit checker (configuration management practice project)
License:        MIT
BuildArch:      noarch
Source0:        %{name}-%{version}.tar.gz

BuildRequires:  python3-devel
BuildRequires:  python3-pip
BuildRequires:  python3-setuptools
BuildRequires:  python3-wheel
Requires:       python3 >= 3.11

%description
tmcheck checks telemetry samples against a versioned parameter limit database and reports
warnings, alarms and unknown parameters. It is the software configuration item of a small
configuration management practice repository.

%prep
%autosetup -n %{name}-%{version}

%build
# nothing to compile – pure Python

%install
%{python3} -m pip install --no-deps --no-build-isolation --no-compile --root %{buildroot} --prefix %{_prefix} .
rm -f %{buildroot}%{python3_sitelib}/%{name}-%{version}.dist-info/direct_url.json
install -Dm0644 data/limits.toml %{buildroot}%{_datadir}/%{name}/limits.toml

%check
PYTHONPATH=%{buildroot}%{python3_sitelib} %{python3} -c "import tmcheck; assert tmcheck.__version__ == '%{version}'"

%files
%license LICENSE
%doc README.md
%{python3_sitelib}/%{name}/
%{python3_sitelib}/%{name}-%{version}.dist-info/
%{_bindir}/%{name}
%{_datadir}/%{name}/limits.toml

%changelog
* Tue Dec 08 2026 Afaq Shaikh - 1.1.0-1
- CR-001: limit database 2.0 with XBAND_PWR
- CR-002: report unknown mnemonics
* Tue Dec 01 2026 Afaq Shaikh - 1.0.0-1
- First release (baseline BL-1.0)
